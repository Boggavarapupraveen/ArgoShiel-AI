import json
from typing import Any, Dict, List, Optional
import httpx
from sqlalchemy.orm import Session
from backend.app.core.config import settings
from backend.app.models.models import User
from .prompts import LANGUAGE_NAMES, SYSTEM_PROMPT_TEMPLATE
from .retrieval import retrieve_relevant_knowledge
from .safety import check_prompt_injection
from .tools import (
    generate_detection_report,
    get_detection_result,
    get_edge_device_status,
    get_user_detection_history,
    request_expert_review,
    retrieve_management_advice,
    retrieve_verified_product_information,
    search_pest_library,
)


async def run_agrobot(
    message: str,
    user: User,
    db: Session,
    language: str = "en",
    detection_session_id: Optional[int] = None,
    confirm_expert_request: bool = False,
) -> Dict[str, Any]:
    is_injection, safety_reply = check_prompt_injection(message)
    if is_injection:
        return {
            "reply": safety_reply,
            "tool_calls": ["safety_guardrail"],
            "references": ["AgroShield AI Safety Protocol"],
            "is_offline_mode": False,
        }

    tool_calls: List[str] = []
    tool_context: Dict[str, Any] = {}
    references: List[str] = []

    # 1. Always retrieve relevant RAG knowledge
    kb_hits = retrieve_relevant_knowledge(message, db, top_k=3)
    if kb_hits:
        tool_context["knowledge_base"] = kb_hits
        references.extend([f"{h['title']} ({h['authority']})" for h in kb_hits])

    # 2. Route tool calls based on context and user query
    lower = message.lower()
    if detection_session_id is not None:
        det = get_detection_result(detection_session_id, user, db)
        tool_context["detection_result"] = det
        tool_calls.append("get_detection_result")
        if "report" in lower:
            tool_context["report"] = generate_detection_report(detection_session_id)
            tool_calls.append("generate_detection_report")
        if any(k in lower for k in ["expert", "review", "consult", "officer"]):
            tool_context["expert_review"] = request_expert_review(
                detection_session_id, user, db, confirmed=confirm_expert_request
            )
            tool_calls.append("request_expert_review")
        if det.get("objects"):
            first_label = det["objects"][0].get("label", "")
            state = det.get("decision_state", "unknown_insect")
            if state == "known_pest":
                tool_context["management_advice"] = retrieve_management_advice(first_label, db)
                tool_calls.append("retrieve_management_advice")
                tool_context["product_check"] = retrieve_verified_product_information(
                    first_label, det.get("crop_type"), state, db
                )
                tool_calls.append("retrieve_verified_product_information")

    if any(k in lower for k in ["history", "previous", "past scans"]):
        tool_context["history"] = get_user_detection_history(user, db)
        tool_calls.append("get_user_detection_history")

    if any(k in lower for k in ["device", "raspberry", "jetson", "edge"]):
        tool_context["edge_devices"] = get_edge_device_status(user, db)
        tool_calls.append("get_edge_device_status")

    lib_hits = search_pest_library(message, db)
    if lib_hits:
        tool_context["pest_library_matches"] = lib_hits
        tool_calls.append("search_pest_library")

    system_prompt = SYSTEM_PROMPT_TEMPLATE.format(
        language_name=LANGUAGE_NAMES.get(language, "English"),
        language_code=language,
        tool_context=json.dumps(tool_context, indent=2, default=str),
    )

    # 3. Call LLM via OpenRouter first, then fallback to Google Gemini API, then offline RAG
    if settings.OPENROUTER_API_KEY:
        try:
            async with httpx.AsyncClient(timeout=25.0) as client:
                resp = await client.post(
                    "https://openrouter.ai/api/v1/chat/completions",
                    headers={
                        "Authorization": f"Bearer {settings.OPENROUTER_API_KEY}",
                        "Content-Type": "application/json",
                    },
                    json={
                        "model": settings.OPENROUTER_MODEL,
                        "messages": [
                            {"role": "system", "content": system_prompt},
                            {"role": "user", "content": message},
                        ],
                        "temperature": 0.2,
                    },
                )
                if resp.status_code == 200:
                    data = resp.json()
                    content = data["choices"][0]["message"]["content"]
                    return {
                        "reply": content,
                        "tool_calls": tool_calls,
                        "references": list(dict.fromkeys(references)),
                        "is_offline_mode": False,
                    }
        except Exception:
            pass

    if settings.GOOGLE_API_KEY:
        try:
            async with httpx.AsyncClient(timeout=25.0) as client:
                resp = await client.post(
                    f"https://generativelanguage.googleapis.com/v1beta/models/{settings.GOOGLE_MODEL}:generateContent?key={settings.GOOGLE_API_KEY}",
                    json={
                        "system_instruction": {"parts": [{"text": system_prompt}]},
                        "contents": [{"role": "user", "parts": [{"text": message}]}],
                        "generationConfig": {"temperature": 0.2},
                    },
                )
                if resp.status_code == 200:
                    data = resp.json()
                    content = data["candidates"][0]["content"]["parts"][0]["text"]
                    return {
                        "reply": content,
                        "tool_calls": tool_calls,
                        "references": list(dict.fromkeys(references)),
                        "is_offline_mode": False,
                    }
        except Exception:
            pass

    # Offline RAG Fallback
    offline_header = (
        "[Offline Knowledge Retrieval Mode — Full online AI is currently unavailable]\n\n"
    )
    parts = [offline_header]
    if "detection_result" in tool_context and "error" not in tool_context["detection_result"]:
        det = tool_context["detection_result"]
        parts.append(f"**Detection Summary (Session #{det['session_id']}):** {det['decision_state']} — {det['explanation']}")
    if "management_advice" in tool_context and "error" not in tool_context["management_advice"]:
        adv = tool_context["management_advice"]
        parts.append(
            f"**IPM Advice for {adv['pest']}:**\n"
            f"- Preventive: {', '.join(adv['preventive_measures'])}\n"
            f"- Biological: {', '.join(adv['biological_control'])}\n"
            f"- Source: {adv['source_reference']}"
        )
    if kb_hits:
        parts.append("**Verified Agricultural Knowledge:**\n" + "\n".join(f"- **{h['title']}** ({h['authority']}): {h['content']}" for h in kb_hits))
    else:
        parts.append("Please ask about a specific crop pest, detection report, IPM practice, or edge device status.")

    return {
        "reply": "\n\n".join(parts),
        "tool_calls": tool_calls,
        "references": list(dict.fromkeys(references)),
        "is_offline_mode": True,
    }
