import csv
import io
from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import FileResponse, StreamingResponse
from sqlalchemy.orm import Session
from ...core.config import settings
from ...core.database import get_db
from ...models.models import DetectionSession, User
from ...schemas.schemas import RecommendationRequest
from ...services.report_service import generate_detection_pdf
from ..deps import get_current_user
from .analytics import model_performance
from .management import get_recommendations

router = APIRouter(prefix="/reports", tags=["Reports"])


@router.get("/detection/{session_id}")
def download_detection_report(
    session_id: int,
    lang: str = Query(default="en", pattern="^(en|hi|te)$"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    session = db.query(DetectionSession).filter(DetectionSession.id == session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Detection session not found")
    if session.user_id != current_user.id and current_user.role not in ("admin", "expert", "researcher"):
        raise HTTPException(status_code=403, detail="Not authorized to download this report")

    recommendation = None
    if session.objects:
        recommendation = get_recommendations(
            RecommendationRequest(
                pest_common_name=session.objects[0].label,
                crop_name=session.crop_type,
                decision_state=session.decision_state,
            ),
            db=db,
        )

    pdf_path = settings.reports_path / f"detection_report_{session.id}_{lang}.pdf"
    generate_detection_pdf(session, current_user, pdf_path, lang=lang, recommendation=recommendation)
    return FileResponse(
        path=str(pdf_path),
        media_type="application/pdf",
        filename=f"AgroShield_Detection_Report_{session.id}_{lang}.pdf",
    )


@router.get("/evaluation")
def download_evaluation_csv(current_user: User = Depends(get_current_user)):
    data = model_performance(current_user)
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["Method", "mAP@0.5", "Known Accuracy", "AUROC", "AUPR", "FPR@95TPR", "Unknown Recall", "Latency (ms)"])
    for m in data.get("methods", []):
        writer.writerow([
            m.get("method"),
            m.get("map_50"),
            m.get("known_accuracy"),
            m.get("auroc"),
            m.get("aupr"),
            m.get("fpr_95_tpr"),
            m.get("unknown_recall"),
            m.get("latency_ms"),
        ])
    buf.seek(0)
    return StreamingResponse(
        iter([buf.getvalue()]),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=agroshield_evaluation_report.csv"},
    )
