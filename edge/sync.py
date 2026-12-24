"""Synchronize offline edge detections and send device health heartbeats to AgroShield server."""
import httpx
from .offline_database import EdgeOfflineDB


def sync_pending(server_url: str, device_uid: str, device_token: str, db: EdgeOfflineDB) -> int:
    unsynced = db.get_unsynced()
    if not unsynced:
        return 0
    payload = {
        "device_uid": device_uid,
        "detections": [
            {
                "crop_type": item["crop_type"],
                "decision_state": item["decision_state"],
                "inference_latency_ms": item["inference_latency_ms"],
                "model_version": item["model_version"],
                "insect_count": item["insect_count"],
                "explanation": item["explanation"],
                "objects": item["objects"],
            }
            for item in unsynced
        ],
    }
    resp = httpx.post(
        f"{server_url.rstrip('/')}/api/v1/devices/sync",
        headers={"X-Device-Token": device_token},
        json=payload,
        timeout=15.0,
    )
    resp.raise_for_status()
    db.mark_synced([item["local_id"] for item in unsynced])
    return len(unsynced)
