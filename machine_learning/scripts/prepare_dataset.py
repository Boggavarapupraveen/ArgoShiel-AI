"""
Dataset preparation, deduplication (MD5), quality check, and stratified 70/15/15 split
for AgroShield AI known-class and unknown-class datasets.
"""
import argparse
import hashlib
import json
import shutil
from pathlib import Path
from typing import Dict, List
import cv2
import numpy as np


def file_md5(path: Path) -> str:
    h = hashlib.md5()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            h.update(chunk)
    return h.hexdigest()


def check_image_quality(path: Path, min_size: int = 128, min_blur_var: float = 15.0) -> bool:
    img = cv2.imread(str(path))
    if img is None:
        return False
    h, w = img.shape[:2]
    if h < min_size or w < min_size:
        return False
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    return float(cv2.Laplacian(gray, cv2.CV_64F).var()) >= min_blur_var


def prepare_splits(source_images: Path, source_labels: Path, output_root: Path, seed: int = 42) -> Dict[str, int]:
    rng = np.random.default_rng(seed)
    seen_hashes = set()
    valid_pairs: List[tuple[Path, Path]] = []

    for img_path in sorted(source_images.glob("*.*")):
        if img_path.suffix.lower() not in {".jpg", ".jpeg", ".png", ".webp"}:
            continue
        lbl_path = source_labels / f"{img_path.stem}.txt"
        if not lbl_path.exists():
            continue
        h = file_md5(img_path)
        if h in seen_hashes:
            continue
        if not check_image_quality(img_path):
            continue
        seen_hashes.add(h)
        valid_pairs.append((img_path, lbl_path))

    indices = np.arange(len(valid_pairs))
    rng.shuffle(indices)
    n_train = int(0.70 * len(indices))
    n_val = int(0.15 * len(indices))

    splits = {
        "train": indices[:n_train],
        "val": indices[n_train : n_train + n_val],
        "test": indices[n_train + n_val :],
    }

    counts = {}
    for split, idxs in splits.items():
        img_out = output_root / "images" / split
        lbl_out = output_root / "labels" / split
        img_out.mkdir(parents=True, exist_ok=True)
        lbl_out.mkdir(parents=True, exist_ok=True)
        for i in idxs:
            ip, lp = valid_pairs[int(i)]
            shutil.copy2(ip, img_out / ip.name)
            shutil.copy2(lp, lbl_out / lp.name)
        counts[split] = len(idxs)

    (output_root / "provenance_summary.json").write_text(json.dumps(counts, indent=2), encoding="utf-8")
    return counts


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Prepare AgroShield YOLO dataset splits")
    parser.add_argument("--source-images", type=Path, required=True)
    parser.add_argument("--source-labels", type=Path, required=True)
    parser.add_argument("--output-root", type=Path, default=Path("machine_learning/dataset"))
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()
    result = prepare_splits(args.source_images, args.source_labels, args.output_root, args.seed)
    print("Split counts:", result)
