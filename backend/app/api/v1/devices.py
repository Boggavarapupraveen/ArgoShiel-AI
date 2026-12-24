from datetime import datetime, timezone
import secrets
from typing import List
from fastapi import APIRouter, Depends, Header, HTTPException, WebSocket, WebSocketDisconnect
from sqlalchemy.orm import Session
from ...core.database import get_db
from ...core.security import get_password_hash, verify_password
from ...models.models import DetectionObject, DetectionSession, DeviceMetric, EdgeDevice, User
from ...schemas.schemas import DeviceHeartbeatRequest, DeviceRegisterRequest, DeviceSyncRequest
from ..deps import get_current_user

router = APIRouter(tags=["Edge Devices"])


class ConnectionManager:
    def __init__(self):
        self.active: List[WebSocket] = []

    async def connect(self, ws: WebSocket):
        await ws.accept()
        self.active.append(ws)

    def disconnect(self, ws: WebSocket):
        if ws in self.active:
            self.active.remove(ws)

    async def broadcast(self, message: dict):
        for ws in list(self.active):
            try:
                await ws.send_json(message)
            except Exception:
                self.disconnect(ws)


ws_manager = ConnectionManager()


def _verify_device(device_uid: str, device_token: str, db: Session) -> EdgeDevice:
    device = db.query(EdgeDevice).filter(EdgeDevice.device_uid == device_uid).first()
    if not device or not verify_password(device_token, device.api_token_hash):
        raise HTTPException(status_code=401, detail="Invalid edge device credentials")
    return device


@router.post("/devices/register")
def register_device(
    payload: DeviceRegisterRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    existing = db.query(EdgeDevice).filter(EdgeDevice.device_uid == payload.device_uid).first()
    if existing:
        raise HTTPException(status_code=400, detail="Device UID already registered")

    raw_token = secrets.token_urlsafe(32)
    device = EdgeDevice(
        device_uid=payload.device_uid,
        device_name=payload.device_name,
        hardware_type=payload.hardware_type,
        owner_id=current_user.id,
        status="online",
        model_version=payload.model_version,
        last_heartbeat=datetime.now(timezone.utc),
        api_token_hash=get_password_hash(raw_token),
    )
    db.add(device)
    db.commit()
    db.refresh(device)
    return {
        "id": device.id,
        "device_uid": device.device_uid,
        "device_name": device.device_name,
        "device_api_token": raw_token,
        "message": "Store device_api_token securely; it will not be shown again.",
    }


@router.post("/devices/heartbeat")
async def device_heartbeat(
    payload: DeviceHeartbeatRequest,
    x_device_token: str = Header(..., alias="X-Device-Token"),
    db: Session = Depends(get_db),
):
    device = _verify_device(payload.device_uid, x_device_token, db)
    device.status = "online"
    device.last_heartbeat = datetime.now(timezone.utc)
    device.total_processed_images = payload.total_processed_images

    metric = DeviceMetric(
        device_id=device.id,
        cpu_pct=payload.cpu_pct,
        ram_pct=payload.ram_pct,
        temperature_c=payload.temperature_c,
        inference_latency_ms=payload.inference_latency_ms,
        fps=payload.fps,
    )
    db.add(metric)
    db.commit()

    await ws_manager.broadcast(
        {
            "event": "device_heartbeat",
            "device_uid": device.device_uid,
            "status": "online",
            "cpu_pct": payload.cpu_pct,
            "ram_pct": payload.ram_pct,
            "temperature_c": payload.temperature_c,
            "inference_latency_ms": payload.inference_latency_ms,
        }
    )
    return {"status": "ok"}


@router.post("/devices/sync")
def sync_device_detections(
    payload: DeviceSyncRequest,
    x_device_token: str = Header(..., alias="X-Device-Token"),
    db: Session = Depends(get_db),
):
    device = _verify_device(payload.device_uid, x_device_token, db)
    synced_ids = []
    owner_id = device.owner_id or 1

    for item in payload.detections:
        session = DetectionSession(
            user_id=owner_id,
            edge_device_id=device.id,
            original_image_path=f"edge://{device.device_uid}/offline_capture.jpg",
            annotated_image_path=None,
            crop_type=item.crop_type,
            decision_state=item.decision_state,
            inference_latency_ms=item.inference_latency_ms,
            model_version=item.model_version,
            is_demo_mode=False,
            insect_count=item.insect_count,
            explanation=item.explanation,
        )
        db.add(session)
        db.flush()
        for obj in item.objects:
            db.add(
                DetectionObject(
                    session_id=session.id,
                    label=obj.get("label", "Unknown"),
                    scientific_name=obj.get("scientific_name"),
                    decision_state=obj.get("decision_state", item.decision_state),
                    confidence=float(obj.get("confidence", 0.0)),
                    unknown_score=float(obj.get("unknown_score", 0.0)),
                    feature_distance=obj.get("feature_distance"),
                    bbox_x1=float(obj.get("bbox", [0, 0, 0, 0])[0]),
                    bbox_y1=float(obj.get("bbox", [0, 0, 0, 0])[1]),
                    bbox_x2=float(obj.get("bbox", [0, 0, 0, 0])[2]),
                    bbox_y2=float(obj.get("bbox", [0, 0, 0, 0])[3]),
                )
            )
        synced_ids.append(session.id)

    device.sync_status = "synced"
    db.commit()
    return {"synced_count": len(synced_ids), "session_ids": synced_ids}


@router.get("/devices")
def list_devices(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    q = db.query(EdgeDevice)
    if current_user.role not in ("admin", "researcher"):
        q = q.filter(EdgeDevice.owner_id == current_user.id)
    devices = q.order_by(EdgeDevice.id.desc()).all()

    out = []
    for d in devices:
        latest = (
            db.query(DeviceMetric)
            .filter(DeviceMetric.device_id == d.id)
            .order_by(DeviceMetric.created_at.desc())
            .first()
        )
        out.append(
            {
                "id": d.id,
                "device_uid": d.device_uid,
                "device_name": d.device_name,
                "hardware_type": d.hardware_type,
                "status": d.status,
                "model_version": d.model_version,
                "last_heartbeat": d.last_heartbeat,
                "total_processed_images": d.total_processed_images,
                "sync_status": d.sync_status,
                "latest_metrics": {
                    "cpu_pct": latest.cpu_pct if latest else None,
                    "ram_pct": latest.ram_pct if latest else None,
                    "temperature_c": latest.temperature_c if latest else None,
                    "inference_latency_ms": latest.inference_latency_ms if latest else None,
                    "fps": latest.fps if latest else None,
                },
            }
        )
    return out


@router.websocket("/ws/devices")
async def devices_ws(ws: WebSocket):
    await ws_manager.connect(ws)
    try:
        while True:
            await ws.receive_text()
    except WebSocketDisconnect:
        ws_manager.disconnect(ws)
