import json
from collections import Counter, defaultdict
from pathlib import Path
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from ...core.database import get_db
from ...models.models import DetectionObject, DetectionSession, EdgeDevice, ExpertRequest, User
from ..deps import get_current_user

router = APIRouter(prefix="/analytics", tags=["Analytics"])

RESULTS_DIR = Path("machine_learning/results")


@router.get("/overview")
def analytics_overview(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    q = db.query(DetectionSession)
    if current_user.role not in ("admin", "researcher", "expert"):
        q = q.filter(DetectionSession.user_id == current_user.id)
    sessions = q.order_by(DetectionSession.created_at.asc()).all()

    total_scans = len(sessions)
    known_count = sum(1 for s in sessions if s.decision_state == "known_pest")
    unknown_count = sum(1 for s in sessions if s.decision_state in ("unknown_insect", "uncertain_detection"))
    avg_latency = round(sum(s.inference_latency_ms for s in sessions) / total_scans, 2) if total_scans else 0.0

    req_q = db.query(ExpertRequest)
    if current_user.role not in ("admin", "expert", "researcher"):
        req_q = req_q.filter(ExpertRequest.user_id == current_user.id)
    expert_requests_count = req_q.count()

    dev_q = db.query(EdgeDevice).filter(EdgeDevice.status == "online")
    if current_user.role not in ("admin", "researcher"):
        dev_q = dev_q.filter(EdgeDevice.owner_id == current_user.id)
    connected_devices = dev_q.count()

    # Trends by date
    trend_map = defaultdict(lambda: {"date": "", "known": 0, "unknown": 0, "total": 0})
    crop_counter = Counter()
    month_counter = Counter()
    for s in sessions:
        day = s.created_at.strftime("%Y-%m-%d")
        trend_map[day]["date"] = day
        trend_map[day]["total"] += 1
        if s.decision_state == "known_pest":
            trend_map[day]["known"] += 1
        elif s.decision_state in ("unknown_insect", "uncertain_detection"):
            trend_map[day]["unknown"] += 1
        if s.crop_type:
            crop_counter[s.crop_type] += 1
        month_counter[s.created_at.strftime("%Y-%m")] += 1

    session_ids = [s.id for s in sessions]
    pest_counter = Counter()
    conf_bins = {"0.0-0.35": 0, "0.35-0.55": 0, "0.55-0.75": 0, "0.75-1.0": 0}
    if session_ids:
        objs = db.query(DetectionObject).filter(DetectionObject.session_id.in_(session_ids)).all()
        for o in objs:
            pest_counter[o.label] += 1
            if o.confidence < 0.35:
                conf_bins["0.0-0.35"] += 1
            elif o.confidence < 0.55:
                conf_bins["0.35-0.55"] += 1
            elif o.confidence < 0.75:
                conf_bins["0.55-0.75"] += 1
            else:
                conf_bins["0.75-1.0"] += 1

    return {
        "cards": {
            "total_scans": total_scans,
            "known_pest_detections": known_count,
            "unknown_insect_detections": unknown_count,
            "expert_review_requests": expert_requests_count,
            "average_inference_latency_ms": avg_latency,
            "connected_edge_devices": connected_devices,
        },
        "trends": list(trend_map.values()),
        "known_vs_unknown": [
            {"name": "Known Pest", "value": known_count},
            {"name": "Unknown / Uncertain", "value": unknown_count},
            {"name": "No Insect", "value": max(0, total_scans - known_count - unknown_count)},
        ],
        "pest_distribution": [{"name": k, "count": v} for k, v in pest_counter.most_common(10)],
        "crop_occurrences": [{"crop": k, "count": v} for k, v in crop_counter.most_common(10)],
        "confidence_distribution": [{"range": k, "count": v} for k, v in conf_bins.items()],
        "monthly_activity": [{"month": k, "scans": v} for k, v in sorted(month_counter.items())],
    }


def _load_json_or_not_evaluated(filename: str, fallback: dict) -> dict:
    path = RESULTS_DIR / filename
    if path.exists():
        try:
            return json.loads(path.read_text(encoding="utf-8"))
        except Exception:
            pass
    return fallback


@router.get("/model-performance")
def model_performance(current_user: User = Depends(get_current_user)):
    return _load_json_or_not_evaluated(
        "evaluation_summary.json",
        {
            "status": "Not evaluated",
            "message": "No trained model evaluation file found at machine_learning/results/evaluation_summary.json. Run machine_learning/scripts/evaluate.py after training.",
            "methods": [
                {"method": "Standard YOLOv8n", "map_50": "Not evaluated", "known_accuracy": "Not evaluated", "auroc": "Not evaluated", "aupr": "Not evaluated", "fpr_95_tpr": "Not evaluated", "unknown_recall": "Not evaluated", "latency_ms": "Not evaluated"},
                {"method": "Confidence Rejection", "map_50": "Not evaluated", "known_accuracy": "Not evaluated", "auroc": "Not evaluated", "aupr": "Not evaluated", "fpr_95_tpr": "Not evaluated", "unknown_recall": "Not evaluated", "latency_ms": "Not evaluated"},
                {"method": "Feature-Distance Rejection", "map_50": "Not evaluated", "known_accuracy": "Not evaluated", "auroc": "Not evaluated", "aupr": "Not evaluated", "fpr_95_tpr": "Not evaluated", "unknown_recall": "Not evaluated", "latency_ms": "Not evaluated"},
                {"method": "Combined Hybrid Rejection", "map_50": "Not evaluated", "known_accuracy": "Not evaluated", "auroc": "Not evaluated", "aupr": "Not evaluated", "fpr_95_tpr": "Not evaluated", "unknown_recall": "Not evaluated", "latency_ms": "Not evaluated"},
            ],
            "dataset_distribution": [],
            "training_history": [],
            "class_metrics": [],
        },
    )


@router.get("/benchmarks")
def edge_benchmarks(current_user: User = Depends(get_current_user)):
    return _load_json_or_not_evaluated(
        "edge_benchmarks.json",
        {
            "status": "Not evaluated",
            "message": "No hardware benchmark file found at machine_learning/results/edge_benchmarks.json. Run machine_learning/scripts/benchmark.py on target hardware.",
            "models": [
                {"format": "PyTorch FP32", "size_mb": "Not evaluated", "avg_latency_ms": "Not evaluated", "p95_latency_ms": "Not evaluated", "fps": "Not evaluated", "ram_mb": "Not evaluated", "accuracy": "Not evaluated"},
                {"format": "ONNX Runtime", "size_mb": "Not evaluated", "avg_latency_ms": "Not evaluated", "p95_latency_ms": "Not evaluated", "fps": "Not evaluated", "ram_mb": "Not evaluated", "accuracy": "Not evaluated"},
                {"format": "INT8 / FP16 Quantized", "size_mb": "Not evaluated", "avg_latency_ms": "Not evaluated", "p95_latency_ms": "Not evaluated", "fps": "Not evaluated", "ram_mb": "Not evaluated", "accuracy": "Not evaluated"},
            ],
        },
    )
