import uuid
from pathlib import Path
from typing import List, Optional
from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, status
from sqlalchemy.orm import Session
from ...core.config import settings
from ...core.database import get_db
from ...models.models import (
    AuditLog,
    DetectionObject,
    DetectionSession,
    PestClass,
    UnknownDetection,
    User,
)
from ...schemas.schemas import DetectionObjectOut, DetectionSessionOut
from ...services.detection_service import detector_service
from ...services.blur_detection import calculate_blur_score
from ...services.severity import estimate_severity
import cv2
from ..deps import get_current_user

router = APIRouter(tags=["Detection"])

ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}


def _validate_image(file: UploadFile, content: bytes) -> str:
    ext = Path(file.filename or "upload.jpg").suffix.lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Unsupported file type. Allowed formats: JPG, JPEG, PNG, WebP.",
        )
    max_bytes = settings.MAX_UPLOAD_SIZE_MB * 1024 * 1024
    if len(content) == 0 or len(content) > max_bytes:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Image size must be between 1 byte and {settings.MAX_UPLOAD_SIZE_MB} MB.",
        )
    return ext


def _serialize_session(s: DetectionSession) -> DetectionSessionOut:
    orig_path = Path(s.original_image_path)
    orig_name = orig_path.name
    ann_name = Path(s.annotated_image_path).name if s.annotated_image_path else None

    cls_map = {
        "known_pest": "known",
        "unknown_insect": "unknown",
        "uncertain_detection": "uncertain",
        "no_insect_detected": "no_insect",
    }
    classification = cls_map.get(s.decision_state, "unknown")
    expert_referral = s.decision_state in ("unknown_insect", "uncertain_detection")

    image_quality = None
    severity = None
    if orig_path.exists():
        img = cv2.imread(str(orig_path))
        if img is not None:
            image_quality = calculate_blur_score(img)
            bboxes = [[o.bbox_x1, o.bbox_y1, o.bbox_x2, o.bbox_y2] for o in s.objects]
            severity = estimate_severity(len(bboxes), bboxes, img.shape)

    return DetectionSessionOut(
        id=s.id,
        decision_state=s.decision_state,
        crop_type=s.crop_type,
        growth_stage=s.growth_stage,
        district=s.district,
        observed_symptoms=s.observed_symptoms,
        affected_area_pct=s.affected_area_pct,
        inference_latency_ms=s.inference_latency_ms,
        model_version=s.model_version,
        is_demo_mode=s.is_demo_mode,
        insect_count=s.insect_count,
        explanation=s.explanation,
        original_image_url=f"/storage/uploads/{orig_name}",
        annotated_image_url=f"/storage/uploads/{ann_name}" if ann_name else None,
        created_at=s.created_at,
        success=True,
        detection_status="completed",
        classification=classification,
        image_quality=image_quality,
        severity=severity,
        expert_referral=expert_referral,
        objects=[
            DetectionObjectOut(
                id=o.id,
                label=o.label,
                scientific_name=o.scientific_name,
                decision_state=o.decision_state,
                confidence=o.confidence,
                unknown_score=o.unknown_score,
                feature_distance=o.feature_distance,
                bbox=[o.bbox_x1, o.bbox_y1, o.bbox_x2, o.bbox_y2],
            )
            for o in s.objects
        ],
    )


def _run_single_detection(
    file: UploadFile,
    content: bytes,
    crop_type: Optional[str],
    growth_stage: Optional[str],
    district: Optional[str],
    observed_symptoms: Optional[str],
    affected_area_pct: Optional[float],
    user: User,
    db: Session,
) -> DetectionSessionOut:
    ext = _validate_image(file, content)
    uid = uuid.uuid4().hex
    orig_path = settings.upload_path / f"{uid}_orig{ext}"
    ann_path = settings.upload_path / f"{uid}_ann.jpg"
    orig_path.write_bytes(content)

    try:
        res = detector_service.detect(orig_path, ann_path, filename_hint=file.filename or "")
    except ValueError as exc:
        orig_path.unlink(missing_ok=True)
        raise HTTPException(status_code=400, detail=str(exc))

    session = DetectionSession(
        user_id=user.id,
        original_image_path=str(orig_path),
        annotated_image_path=str(ann_path),
        crop_type=crop_type,
        growth_stage=growth_stage,
        district=district,
        observed_symptoms=observed_symptoms,
        affected_area_pct=affected_area_pct,
        decision_state=res["decision_state"],
        inference_latency_ms=res["inference_latency_ms"],
        model_version=res["model_version"],
        is_demo_mode=res["is_demo_mode"],
        insect_count=res["insect_count"],
        explanation=res["explanation"],
    )
    db.add(session)
    db.flush()

    for obj in res["objects"]:
        pest_cls = None
        if obj["class_index"] is not None:
            pest_cls = db.query(PestClass).filter(PestClass.class_index == obj["class_index"]).first()
        det_obj = DetectionObject(
            session_id=session.id,
            pest_class_id=pest_cls.id if pest_cls else None,
            label=obj["label"],
            scientific_name=obj["scientific_name"],
            decision_state=obj["decision_state"],
            confidence=obj["confidence"],
            unknown_score=obj["unknown_score"],
            feature_distance=obj["feature_distance"],
            bbox_x1=obj["bbox"][0],
            bbox_y1=obj["bbox"][1],
            bbox_x2=obj["bbox"][2],
            bbox_y2=obj["bbox"][3],
        )
        db.add(det_obj)
        db.flush()

        if obj["decision_state"] in ("unknown_insect", "uncertain_detection"):
            db.add(
                UnknownDetection(
                    session_id=session.id,
                    detection_object_id=det_obj.id,
                    unknown_score=obj["unknown_score"],
                    feature_distance=obj["feature_distance"],
                    rejection_reason=res["explanation"],
                    image_quality_note="Ensure sharp macro focus and diffused daylight if retaking.",
                )
            )

    db.add(AuditLog(user_id=user.id, action="detect_image", resource_type="detection_session", resource_id=str(session.id)))
    db.commit()
    db.refresh(session)
    return _serialize_session(session)


@router.post("/detect/image", response_model=DetectionSessionOut)
async def detect_image(
    file: UploadFile = File(...),
    crop_type: Optional[str] = Form(default=None),
    growth_stage: Optional[str] = Form(default=None),
    district: Optional[str] = Form(default=None),
    observed_symptoms: Optional[str] = Form(default=None),
    affected_area_pct: Optional[float] = Form(default=None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    content = await file.read()
    return _run_single_detection(
        file, content, crop_type, growth_stage, district, observed_symptoms, affected_area_pct, current_user, db
    )


@router.post("/detect/batch", response_model=List[DetectionSessionOut])
async def detect_batch(
    files: List[UploadFile] = File(...),
    crop_type: Optional[str] = Form(default=None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if len(files) > 10:
        raise HTTPException(status_code=400, detail="Maximum 10 images allowed per batch")
    outputs = []
    for f in files:
        content = await f.read()
        outputs.append(_run_single_detection(f, content, crop_type, None, None, None, None, current_user, db))
    return outputs


@router.get("/detections", response_model=List[DetectionSessionOut])
def list_detections(
    decision_state: Optional[str] = None,
    crop_type: Optional[str] = None,
    limit: int = 50,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    q = db.query(DetectionSession)
    if current_user.role not in ("admin", "researcher", "expert"):
        q = q.filter(DetectionSession.user_id == current_user.id)
    if decision_state:
        q = q.filter(DetectionSession.decision_state == decision_state)
    if crop_type:
        q = q.filter(DetectionSession.crop_type == crop_type)
    sessions = q.order_by(DetectionSession.created_at.desc()).limit(min(limit, 200)).all()
    return [_serialize_session(s) for s in sessions]


@router.get("/detections/{session_id}", response_model=DetectionSessionOut)
def get_detection(
    session_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    s = db.query(DetectionSession).filter(DetectionSession.id == session_id).first()
    if not s:
        raise HTTPException(status_code=404, detail="Detection session not found")
    if s.user_id != current_user.id and current_user.role not in ("admin", "expert", "researcher"):
        raise HTTPException(status_code=403, detail="Not authorized to view this detection")
    return _serialize_session(s)


@router.delete("/detections/{session_id}")
def delete_detection(
    session_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    s = db.query(DetectionSession).filter(DetectionSession.id == session_id).first()
    if not s:
        raise HTTPException(status_code=404, detail="Detection session not found")
    if s.user_id != current_user.id and current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Not authorized to delete this detection")
    Path(s.original_image_path).unlink(missing_ok=True)
    if s.annotated_image_path:
        Path(s.annotated_image_path).unlink(missing_ok=True)
    db.delete(s)
    db.add(AuditLog(user_id=current_user.id, action="delete_detection", resource_type="detection_session", resource_id=str(session_id)))
    db.commit()
    return {"message": "Detection deleted"}
