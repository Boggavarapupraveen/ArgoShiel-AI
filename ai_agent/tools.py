from typing import Any, Dict, List, Optional
from sqlalchemy.orm import Session
from backend.app.models.models import (
    DetectionSession,
    EdgeDevice,
    ExpertRequest,
    PestClass,
    PesticideProduct,
    ProductRegistration,
    User,
)
from .safety import validate_chemical_advice_allowed


def get_detection_result(session_id: int, user: User, db: Session) -> Dict[str, Any]:
    s = db.query(DetectionSession).filter(DetectionSession.id == session_id).first()
    if not s or (s.user_id != user.id and user.role not in ("admin", "expert", "researcher")):
        return {"error": "Detection session not found or unauthorized"}
    return {
        "session_id": s.id,
        "decision_state": s.decision_state,
        "crop_type": s.crop_type,
        "inference_latency_ms": s.inference_latency_ms,
        "model_version": s.model_version,
        "is_demo_mode": s.is_demo_mode,
        "explanation": s.explanation,
        "objects": [
            {
                "label": o.label,
                "scientific_name": o.scientific_name,
                "decision_state": o.decision_state,
                "confidence": o.confidence,
                "unknown_score": o.unknown_score,
                "feature_distance": o.feature_distance,
            }
            for o in s.objects
        ],
    }


def search_pest_library(query: str, db: Session) -> List[Dict[str, Any]]:
    pests = db.query(PestClass).all()
    q = query.lower()
    matches = []
    for p in pests:
        if q in p.common_name.lower() or q in p.scientific_name.lower() or any(
            q in c.lower() for c in (p.info.affected_crops if p.info else [])
        ):
            matches.append(
                {
                    "id": p.id,
                    "common_name": p.common_name,
                    "scientific_name": p.scientific_name,
                    "is_beneficial": p.is_beneficial,
                    "affected_crops": p.info.affected_crops if p.info else [],
                    "symptoms": p.info.symptoms if p.info else "",
                }
            )
    return matches[:5]


def retrieve_management_advice(pest_name: str, db: Session) -> Dict[str, Any]:
    p = db.query(PestClass).filter(PestClass.common_name.ilike(f"%{pest_name}%")).first()
    if not p or not p.recommendations:
        return {"error": f"No verified IPM profile found for '{pest_name}'"}
    r = p.recommendations[0]
    return {
        "pest": p.common_name,
        "scientific_name": p.scientific_name,
        "is_beneficial": p.is_beneficial,
        "preventive_measures": r.preventive_measures,
        "cultural_control": r.cultural_control,
        "mechanical_control": r.mechanical_control,
        "biological_control": r.biological_control,
        "economic_threshold": p.info.economic_threshold if p.info else None,
        "source_reference": r.source_reference,
    }


def retrieve_verified_product_information(
    pest_name: str, crop_name: Optional[str], decision_state: str, db: Session
) -> Dict[str, Any]:
    allowed, msg = validate_chemical_advice_allowed(decision_state, bool(crop_name))
    if not allowed:
        return {"chemical_allowed": False, "message": msg, "products": []}
    regs = (
        db.query(ProductRegistration)
        .join(PesticideProduct)
        .filter(
            ProductRegistration.crop_name.ilike(crop_name.strip()),
            ProductRegistration.pest_common_name.ilike(pest_name.strip()),
            ProductRegistration.is_active.is_(True),
            PesticideProduct.is_verified.is_(True),
            PesticideProduct.is_restricted.is_(False),
        )
        .all()
    )
    if not regs:
        return {
            "chemical_allowed": False,
            "message": "Chemical recommendation requires confirmation from an agricultural expert.",
            "products": [],
        }
    return {
        "chemical_allowed": True,
        "products": [
            {
                "product_name": r.product.product_name,
                "active_ingredient": r.product.active_ingredient,
                "official_label_url": r.product.official_label_url,
            }
            for r in regs
        ],
    }


def get_user_detection_history(user: User, db: Session, limit: int = 5) -> List[Dict[str, Any]]:
    sessions = (
        db.query(DetectionSession)
        .filter(DetectionSession.user_id == user.id)
        .order_by(DetectionSession.created_at.desc())
        .limit(limit)
        .all()
    )
    return [
        {
            "session_id": s.id,
            "decision_state": s.decision_state,
            "crop_type": s.crop_type,
            "insect_count": s.insect_count,
            "created_at": s.created_at.isoformat(),
        }
        for s in sessions
    ]


def generate_detection_report(session_id: int) -> Dict[str, str]:
    return {"report_url": f"/api/v1/reports/detection/{session_id}"}


def request_expert_review(session_id: int, user: User, db: Session, confirmed: bool) -> Dict[str, Any]:
    if not confirmed:
        return {
            "requires_confirmation": True,
            "message": "Please confirm if you would like me to submit an expert consultation request for this scan.",
        }
    req = ExpertRequest(session_id=session_id, user_id=user.id, status="pending", farmer_notes="Submitted via AgroBot")
    db.add(req)
    db.commit()
    db.refresh(req)
    return {"submitted": True, "request_id": req.id, "status": req.status}


def get_edge_device_status(user: User, db: Session) -> List[Dict[str, Any]]:
    q = db.query(EdgeDevice)
    if user.role not in ("admin", "researcher"):
        q = q.filter(EdgeDevice.owner_id == user.id)
    return [
        {
            "device_uid": d.device_uid,
            "device_name": d.device_name,
            "status": d.status,
            "sync_status": d.sync_status,
        }
        for d in q.all()
    ]
