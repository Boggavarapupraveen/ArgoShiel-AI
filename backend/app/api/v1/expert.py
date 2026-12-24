from pathlib import Path
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ...core.database import get_db
from ...models.models import AuditLog, DetectionSession, ExpertRequest, ExpertReview, User
from ...schemas.schemas import ExpertRequestCreate, ExpertReviewUpdate
from ..deps import get_current_user, require_roles

router = APIRouter(prefix="/expert", tags=["Expert Consultation"])


def _serialize_request(r: ExpertRequest, db: Session) -> dict:
    session = db.query(DetectionSession).filter(DetectionSession.id == r.session_id).first()
    return {
        "id": r.id,
        "session_id": r.session_id,
        "user_id": r.user_id,
        "status": r.status,
        "farmer_notes": r.farmer_notes,
        "crop_type": r.crop_type,
        "district": r.district,
        "created_at": r.created_at,
        "annotated_image_url": (
            f"/storage/uploads/{Path(session.annotated_image_path).name}"
            if session and session.annotated_image_path
            else None
        ),
        "decision_state": session.decision_state if session else None,
        "reviews": [
            {
                "id": rev.id,
                "expert_id": rev.expert_id,
                "verified_identification": rev.verified_identification,
                "is_beneficial": rev.is_beneficial,
                "management_advice": rev.management_advice,
                "approved_for_retraining": rev.approved_for_retraining,
                "created_at": rev.created_at,
            }
            for rev in r.reviews
        ],
    }


@router.post("/requests")
def create_expert_request(
    payload: ExpertRequestCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    session = db.query(DetectionSession).filter(DetectionSession.id == payload.session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Detection session not found")
    if session.user_id != current_user.id and current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Cannot submit expert request for another user's scan")

    req = ExpertRequest(
        session_id=payload.session_id,
        user_id=current_user.id,
        farmer_notes=payload.farmer_notes,
        crop_type=payload.crop_type or session.crop_type,
        district=payload.district or session.district,
        status="pending",
    )
    db.add(req)
    db.add(AuditLog(user_id=current_user.id, action="expert_request_created", resource_type="expert_request"))
    db.commit()
    db.refresh(req)
    return _serialize_request(req, db)


@router.get("/requests")
def list_expert_requests(
    status: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    q = db.query(ExpertRequest)
    if current_user.role not in ("expert", "admin", "researcher"):
        q = q.filter(ExpertRequest.user_id == current_user.id)
    if status:
        q = q.filter(ExpertRequest.status == status)
    items = q.order_by(ExpertRequest.created_at.desc()).all()
    return [_serialize_request(r, db) for r in items]


@router.patch("/requests/{request_id}")
def review_expert_request(
    request_id: int,
    payload: ExpertReviewUpdate,
    current_user: User = Depends(require_roles(["expert", "admin"])),
    db: Session = Depends(get_db),
):
    req = db.query(ExpertRequest).filter(ExpertRequest.id == request_id).first()
    if not req:
        raise HTTPException(status_code=404, detail="Expert request not found")

    req.status = payload.status
    review = ExpertReview(
        request_id=req.id,
        expert_id=current_user.id,
        verified_identification=payload.verified_identification,
        is_beneficial=payload.is_beneficial,
        management_advice=payload.management_advice,
        approved_for_retraining=payload.approved_for_retraining,
    )
    db.add(review)
    db.add(AuditLog(user_id=current_user.id, action="expert_review_submitted", resource_type="expert_request", resource_id=str(req.id)))
    db.commit()
    db.refresh(req)
    return _serialize_request(req, db)


@router.get("/export-verified")
def export_verified_annotations(
    current_user: User = Depends(require_roles(["expert", "researcher", "admin"])),
    db: Session = Depends(get_db),
):
    reviews = db.query(ExpertReview).filter(ExpertReview.approved_for_retraining.is_(True)).all()
    return [
        {
            "review_id": r.id,
            "request_id": r.request_id,
            "verified_identification": r.verified_identification,
            "is_beneficial": r.is_beneficial,
            "approved_at": r.created_at,
        }
        for r in reviews
    ]
