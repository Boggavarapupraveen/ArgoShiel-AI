from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ai_agent.agent import run_agrobot
from ...core.database import get_db
from ...models.models import ChatMessage, ChatSession, User
from ...schemas.schemas import AgentChatRequest
from ..deps import get_current_user

router = APIRouter(prefix="/agent", tags=["AI Agriculture Agent (AgroBot)"])


@router.post("/chat")
async def chat_with_agrobot(
    payload: AgentChatRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if payload.session_id:
        chat_session = (
            db.query(ChatSession)
            .filter(ChatSession.id == payload.session_id, ChatSession.user_id == current_user.id)
            .first()
        )
        if not chat_session:
            raise HTTPException(status_code=404, detail="Chat session not found")
    else:
        chat_session = ChatSession(
            user_id=current_user.id,
            title=payload.message[:60],
            language=payload.language,
        )
        db.add(chat_session)
        db.flush()

    db.add(ChatMessage(session_id=chat_session.id, sender="user", content=payload.message))

    result = await run_agrobot(
        message=payload.message,
        user=current_user,
        db=db,
        language=payload.language,
        detection_session_id=payload.detection_session_id,
        confirm_expert_request=payload.confirm_expert_request,
    )

    assistant_msg = ChatMessage(
        session_id=chat_session.id,
        sender="assistant",
        content=result["reply"],
        tool_calls=result["tool_calls"],
        references=result["references"],
        is_offline_mode=result["is_offline_mode"],
    )
    db.add(assistant_msg)
    db.commit()

    return {
        "session_id": chat_session.id,
        "reply": result["reply"],
        "tool_calls": result["tool_calls"],
        "references": result["references"],
        "is_offline_mode": result["is_offline_mode"],
    }


@router.get("/history")
def get_chat_history(
    session_id: int | None = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    q = db.query(ChatSession).filter(ChatSession.user_id == current_user.id)
    if session_id is not None:
        q = q.filter(ChatSession.id == session_id)
    sessions = q.order_by(ChatSession.updated_at.desc()).limit(20).all()
    return [
        {
            "session_id": s.id,
            "title": s.title,
            "language": s.language,
            "updated_at": s.updated_at,
            "messages": [
                {
                    "id": m.id,
                    "sender": m.sender,
                    "content": m.content,
                    "tool_calls": m.tool_calls,
                    "references": m.references,
                    "is_offline_mode": m.is_offline_mode,
                    "created_at": m.created_at,
                }
                for m in s.messages
            ],
        }
        for s in sessions
    ]
