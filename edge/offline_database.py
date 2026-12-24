"""Offline SQLite storage for edge devices (Raspberry Pi / Jetson Nano)."""
import json
import sqlite3
from pathlib import Path
from typing import Any, Dict, List


class EdgeOfflineDB:
    def __init__(self, db_path: Path = Path("edge_offline.db")) -> None:
        self.db_path = db_path
        self.conn = sqlite3.connect(str(db_path))
        self.conn.row_factory = sqlite3.Row
        self._init_tables()

    def _init_tables(self) -> None:
        self.conn.execute(
            """
            CREATE TABLE IF NOT EXISTS pending_detections (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                crop_type TEXT,
                decision_state TEXT NOT NULL,
                inference_latency_ms REAL NOT NULL,
                model_version TEXT NOT NULL,
                insect_count INTEGER NOT NULL,
                explanation TEXT NOT NULL,
                objects_json TEXT NOT NULL,
                synced INTEGER DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        self.conn.commit()

    def save_detection(self, payload: Dict[str, Any]) -> int:
        cur = self.conn.execute(
            """
            INSERT INTO pending_detections
            (crop_type, decision_state, inference_latency_ms, model_version, insect_count, explanation, objects_json)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                payload.get("crop_type"),
                payload["decision_state"],
                payload["inference_latency_ms"],
                payload["model_version"],
                payload["insect_count"],
                payload["explanation"],
                json.dumps(payload.get("objects", [])),
            ),
        )
        self.conn.commit()
        return int(cur.lastrowid)

    def get_unsynced(self) -> List[Dict[str, Any]]:
        rows = self.conn.execute("SELECT * FROM pending_detections WHERE synced = 0").fetchall()
        return [
            {
                "local_id": r["id"],
                "crop_type": r["crop_type"],
                "decision_state": r["decision_state"],
                "inference_latency_ms": r["inference_latency_ms"],
                "model_version": r["model_version"],
                "insect_count": r["insect_count"],
                "explanation": r["explanation"],
                "objects": json.loads(r["objects_json"]),
            }
            for r in rows
        ]

    def mark_synced(self, local_ids: List[int]) -> None:
        if not local_ids:
            return
        placeholders = ",".join("?" for _ in local_ids)
        self.conn.execute(f"UPDATE pending_detections SET synced = 1 WHERE id IN ({placeholders})", local_ids)
        self.conn.commit()
