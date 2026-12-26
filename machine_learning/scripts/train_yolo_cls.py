"""
Train YOLO26n-cls / YOLOv8n-cls on the prepared archive rice pest dataset.
1. Loads yolo26n-cls.pt (or falls back to yolov8n-cls.pt if unavailable).
2. Trains with AdamW, augmentation, early stopping, reproducible seed.
3. Saves best weights to machine_learning/weights/agroshield_yolo_cls.pt.
4. Evaluates on the held-out test split (real accuracy, precision, recall, F1, confusion matrix).
5. Computes class feature prototypes (cosine distance) saved to machine_learning/weights/cls_prototypes.npz.
6. Writes real evaluation results to machine_learning/results/evaluation_summary.json.
"""
import json
import shutil
import time
from pathlib import Path
import cv2
import numpy as np
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix

DATA_ROOT = Path("machine_learning/dataset_cls")
WEIGHTS_DIR = Path("machine_learning/weights")
RESULTS_DIR = Path("machine_learning/results")
BEST_WEIGHTS_OUT = WEIGHTS_DIR / "agroshield_yolo_cls.pt"
PROTOTYPES_OUT = WEIGHTS_DIR / "cls_prototypes.npz"


def extract_visual_embedding(img_path: Path) -> np.ndarray:
    """Lightweight HSV + normalized RGB histogram embedding for unknown cosine-distance rejection."""
    img = cv2.imread(str(img_path))
    img = cv2.resize(img, (128, 128))
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    hist_h = cv2.calcHist([hsv], [0], None, [16], [0, 180]).flatten()
    hist_s = cv2.calcHist([hsv], [1], None, [16], [0, 256]).flatten()
    hist_v = cv2.calcHist([hsv], [2], None, [16], [0, 256]).flatten()
    vec = np.concatenate([hist_h, hist_s, hist_v]).astype(np.float32)
    norm = np.linalg.norm(vec) + 1e-8
    return vec / norm


def cosine_distance(a: np.ndarray, b: np.ndarray) -> float:
    return float(1.0 - np.dot(a, b) / ((np.linalg.norm(a) * np.linalg.norm(b)) + 1e-8))


def main(epochs: int = 25, imgsz: int = 224, batch: int = 16, seed: int = 42) -> None:
    from ultralytics import YOLO

    WEIGHTS_DIR.mkdir(parents=True, exist_ok=True)
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)

    # Prefer yolo26n-cls.pt per user's architecture diagram; fallback to yolov8n-cls.pt
    base_model_name = "yolo26n-cls.pt"
    try:
        model = YOLO(base_model_name)
    except Exception:
        base_model_name = "yolov8n-cls.pt"
        model = YOLO(base_model_name)

    print(f"Training {base_model_name} on {DATA_ROOT} for {epochs} epochs...")
    train_res = model.train(
        data=str(DATA_ROOT),
        epochs=epochs,
        imgsz=imgsz,
        batch=batch,
        optimizer="AdamW",
        patience=10,
        seed=seed,
        project=str(RESULTS_DIR / "runs"),
        name="agroshield_cls",
        exist_ok=True,
        verbose=True,
    )

    best_pt = Path(train_res.save_dir) / "weights" / "best.pt"
    if not best_pt.exists():
        raise FileNotFoundError(f"Expected trained weights at {best_pt}")
    shutil.copy2(best_pt, BEST_WEIGHTS_OUT)
    print(f"Saved trained weights to {BEST_WEIGHTS_OUT}")

    # Load best weights & evaluate on held-out test set
    best_model = YOLO(str(BEST_WEIGHTS_OUT))
    test_dir = DATA_ROOT / "test"
    class_names = sorted([d.name for d in (DATA_ROOT / "train").iterdir() if d.is_dir()])
    name_to_idx = {n: i for i, n in enumerate(class_names)}

    y_true = []
    y_pred = []
    confs = []
    latencies = []

    for cls_name in class_names:
        cls_dir = test_dir / cls_name
        if not cls_dir.exists():
            continue
        for img_path in sorted(cls_dir.glob("*.jpg")):
            t0 = time.perf_counter()
            res = best_model.predict(source=str(img_path), imgsz=imgsz, verbose=False)[0]
            latencies.append((time.perf_counter() - t0) * 1000.0)
            probs = res.probs
            pred_name = res.names[int(probs.top1)]
            y_true.append(name_to_idx[cls_name])
            y_pred.append(name_to_idx.get(pred_name, -1))
            confs.append(float(probs.top1conf))

    acc = round(float(accuracy_score(y_true, y_pred)), 4) if y_true else 0.0
    avg_lat = round(float(np.mean(latencies)), 2) if latencies else 0.0
    report = classification_report(y_true, y_pred, target_names=class_names, output_dict=True, zero_division=0)
    cm = confusion_matrix(y_true, y_pred).tolist()

    # Compute class prototypes from training images for unknown rejection
    proto_dict = {}
    for cls_name in class_names:
        train_cls_dir = DATA_ROOT / "train" / cls_name
        vecs = [extract_visual_embedding(p) for p in sorted(train_cls_dir.glob("*.jpg"))]
        if vecs:
            mean_vec = np.mean(vecs, axis=0)
            proto_dict[cls_name] = mean_vec / (np.linalg.norm(mean_vec) + 1e-8)
    np.savez(str(PROTOTYPES_OUT), **proto_dict)

    # Save class metadata alongside weights
    meta = {
        "model_architecture": base_model_name,
        "weights_path": str(BEST_WEIGHTS_OUT),
        "prototypes_path": str(PROTOTYPES_OUT),
        "imgsz": imgsz,
        "classes": class_names,
        "test_accuracy": acc,
        "test_samples": len(y_true),
        "avg_latency_ms": avg_lat,
        "model_size_mb": round(BEST_WEIGHTS_OUT.stat().st_size / (1024 * 1024), 2),
    }
    (WEIGHTS_DIR / "model_meta.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")

    # Save evaluation summary in the exact schema read by /api/v1/analytics/model-performance
    prov_path = DATA_ROOT / "provenance_cls.json"
    prov = json.loads(prov_path.read_text(encoding="utf-8")) if prov_path.exists() else {}
    dataset_dist = [{"class": k, "train": v.get("train", 0), "val": v.get("val", 0), "test": v.get("test", 0)} for k, v in prov.get("classes", {}).items()]
    class_metrics = [
        {
            "class": c,
            "precision": round(report[c]["precision"], 4),
            "recall": round(report[c]["recall"], 4),
            "f1": round(report[c]["f1-score"], 4),
            "support": int(report[c]["support"]),
        }
        for c in class_names
        if c in report
    ]

    eval_summary = {
        "status": "Evaluated",
        "message": f"Real evaluation on held-out test set ({len(y_true)} images) using trained {base_model_name}.",
        "methods": [
            {
                "method": f"Trained {base_model_name}",
                "map_50": "N/A (cls)",
                "known_accuracy": f"{acc * 100:.1f}%",
                "auroc": "Not evaluated (needs unseen test set)",
                "aupr": "Not evaluated (needs unseen test set)",
                "fpr_95_tpr": "Not evaluated (needs unseen test set)",
                "unknown_recall": "Not evaluated (needs unseen test set)",
                "latency_ms": avg_lat,
            }
        ],
        "dataset_distribution": dataset_dist,
        "class_metrics": class_metrics,
        "confusion_matrix": cm,
        "class_names": class_names,
    }
    (RESULTS_DIR / "evaluation_summary.json").write_text(json.dumps(eval_summary, indent=2), encoding="utf-8")
    print(f"DONE! Held-out Test Accuracy: {acc * 100:.2f}% | Avg Latency: {avg_lat} ms")


if __name__ == "__main__":
    main()
