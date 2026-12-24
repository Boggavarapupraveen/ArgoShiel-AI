import json
import math
import re
from pathlib import Path
from typing import Dict, List
from sqlalchemy.orm import Session
from backend.app.models.models import KnowledgeSource, PestClass

KB_PATH = Path(__file__).parent / "knowledge_base" / "ipm_knowledge.json"


def _tokenize(text: str) -> List[str]:
    return re.findall(r"[a-z0-9]+", text.lower())


def _cosine_tf(q_tokens: List[str], d_tokens: List[str]) -> float:
    if not q_tokens or not d_tokens:
        return 0.0
    q_freq: Dict[str, int] = {}
    d_freq: Dict[str, int] = {}
    for t in q_tokens:
        q_freq[t] = q_freq.get(t, 0) + 1
    for t in d_tokens:
        d_freq[t] = d_freq.get(t, 0) + 1
    dot = sum(q_freq[k] * d_freq.get(k, 0) for k in q_freq)
    norm_q = math.sqrt(sum(v * v for v in q_freq.values()))
    norm_d = math.sqrt(sum(v * v for v in d_freq.values()))
    return dot / (norm_q * norm_d + 1e-8)


def retrieve_relevant_knowledge(query: str, db: Session, top_k: int = 4) -> List[Dict[str, str]]:
    docs: List[Dict[str, str]] = []

    # 1. Database KnowledgeSource entries
    for ks in db.query(KnowledgeSource).all():
        docs.append({"title": ks.title, "authority": ks.authority, "content": ks.content})

    # 2. PestClass + IPM summaries
    for p in db.query(PestClass).all():
        info = p.info
        rec = p.recommendations[0] if p.recommendations else None
        text = (
            f"{p.common_name} ({p.scientific_name}). "
            f"Crops: {', '.join(info.affected_crops) if info else ''}. "
            f"Symptoms: {info.symptoms if info else ''}. "
            f"Biological control: {', '.join(rec.biological_control) if rec else ''}. "
            f"Preventive: {', '.join(rec.preventive_measures) if rec else ''}."
        )
        docs.append(
            {
                "title": f"{p.common_name} IPM Profile",
                "authority": rec.source_reference if rec else "ICAR / AgroShield",
                "content": text,
            }
        )

    # 3. Local offline JSON knowledge base
    if KB_PATH.exists():
        try:
            for item in json.loads(KB_PATH.read_text(encoding="utf-8")):
                docs.append(item)
        except Exception:
            pass

    q_tokens = _tokenize(query)
    scored = []
    for d in docs:
        score = _cosine_tf(q_tokens, _tokenize(f"{d['title']} {d['content']}"))
        if score > 0:
            scored.append((score, d))

    scored.sort(key=lambda x: x[0], reverse=True)
    return [d for _, d in scored[:top_k]]
