"""Train YOLOv8n with transfer learning for AgroShield AI."""
import argparse
from pathlib import Path


def train(data_yaml: Path, epochs: int, imgsz: int, batch: int, seed: int, project: Path) -> None:
    from ultralytics import YOLO

    model = YOLO("yolov8n.pt")
    model.train(
        data=str(data_yaml),
        epochs=epochs,
        imgsz=imgsz,
        batch=batch,
        optimizer="AdamW",
        patience=20,
        seed=seed,
        project=str(project),
        name="agroshield_yolov8n",
        hsv_h=0.015,
        hsv_s=0.6,
        hsv_v=0.4,
        degrees=15.0,
        fliplr=0.5,
        mosaic=1.0,
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--data", type=Path, default=Path("machine_learning/configs/dataset.yaml"))
    parser.add_argument("--epochs", type=int, default=100)
    parser.add_argument("--imgsz", type=int, default=640)
    parser.add_argument("--batch", type=int, default=16)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--project", type=Path, default=Path("machine_learning/results/runs"))
    args = parser.parse_args()
    train(args.data, args.epochs, args.imgsz, args.batch, args.seed, args.project)
