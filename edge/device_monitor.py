"""Edge device hardware telemetry & heartbeat sender."""
import os
from pathlib import Path
import httpx


def read_cpu_temp_celsius() -> float | None:
    thermal = Path("/sys/class/thermal/thermal_zone0/temp")
    if thermal.exists():
        try:
            return round(int(thermal.read_text().strip()) / 1000.0, 1)
        except Exception:
            return None
    return None


def send_heartbeat(
    server_url: str,
    device_uid: str,
    device_token: str,
    latency_ms: float,
    processed_count: int,
) -> None:
    try:
        import psutil
        cpu_pct = psutil.cpu_percent(interval=0.2)
        ram_pct = psutil.virtual_memory().percent
    except ImportError:
        cpu_pct = 0.0
        ram_pct = 0.0

    httpx.post(
        f"{server_url.rstrip('/')}/api/v1/devices/heartbeat",
        headers={"X-Device-Token": device_token},
        json={
            "device_uid": device_uid,
            "cpu_pct": cpu_pct,
            "ram_pct": ram_pct,
            "temperature_c": read_cpu_temp_celsius(),
            "inference_latency_ms": latency_ms,
            "fps": round(1000.0 / max(latency_ms, 1.0), 2),
            "total_processed_images": processed_count,
        },
        timeout=10.0,
    )
