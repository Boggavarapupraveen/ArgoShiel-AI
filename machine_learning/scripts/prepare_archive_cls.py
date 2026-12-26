"""
Prepare classification dataset from archive/dataset/<class_name>/*
Steps (matching AgroShield AI architecture diagram):
1. Deduplicate images (MD5) & remove corrupted files
2. Compute OpenCV Laplacian variance (blur score) & apply optional sharpening if blurry
3. Resize to 640x640 for consistent YOLO input
4. Stratified 70% train / 15% val / 15% test split (no data leakage)
5. Save exact dataset counts to machine_learning/dataset_cls/provenance_cls.json
"""
import hashlib
import json
import random
import shutil
from pathlib import Path
import cv2
import numpy as np

ARCHIVE_ROOT = Path("archive/dataset")
OUT_ROOT = Path("machine_learning/dataset_cls")
VALID_EXTS = {".jpg", ".jpeg", ".png", ".webp", ".bmp"}

# Canonical clean folder names -> DB pest common_name mapping
CLASS_MAP = {
    "green leafhopper": "green_leafhopper",
    "planthopper": "planthopper",
    "rice bug": "rice_bug",
    "rice leaf roller": "rice_leaf_roller",
    "Rice stem borer": "rice_stem_borer",
}


def md5_file(path: Path) -> str:
    h = hashlib.md5()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            h.update(chunk)
    return h.hexdigest()


def preprocess_opencv(img: np.ndarray, blur_threshold: float = 80.0, size: int = 224) -> tuple[np.ndarray, float, bool]:
    """Laplacian variance blur check -> sharpen if blurry -> resize."""
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    lap_var = float(cv2.Laplacian(gray, cv2.CV_64F).var())
    sharpened = False
    if lap_var < blur_threshold:
        kernel = np.array([[0, -1, 0], [-1, 5, -1], [0, -1, 0]], dtype=np.float32)
        img = cv2.filter2D(img, -1, kernel)
        sharpened = True
    resized = cv2.resize(img, (size, size), interpolation=cv2.INTER_AREA)
    return resized, round(lap_var, 2), sharpened


def prepare_dataset(seed: int = 42) -> dict:
    rng = random.Random(seed)
    if OUT_ROOT.exists():
        shutil.rmtree(OUT_ROOT)

    seen_hashes = set()
    summary = {"seed": seed, "classes": {}, "totals": {"train": 0, "val": 0, "test": 0, "duplicates_removed": 0, "corrupted_removed": 0, "sharpened": 0}}

    for folder_name, clean_name in CLASS_MAP.items():
        src_dir = ARCHIVE_ROOT / folder_name
        if not src_dir.exists():
            continue

        valid_imgs = []
        for p in sorted(src_dir.iterdir()):
            if not p.is_file() or p.suffix.lower() not in VALID_EXTS:
                continue
            digest = md5_file(p)
            if digest in seen_hashes:
                summary["totals"]["duplicates_removed"] += 1
                continue
            img = cv2.imread(str(p))
            if img is None:
                summary["totals"]["corrupted_removed"] += 1
                continue
            seen_hashes.add(digest)
            valid_imgs.append((p, img))

        rng.shuffle(valid_imgs)
        n = len(valid_imgs)
        n_train = max(1, int(0.70 * n))
        n_val = max(1, int(0.15 * n))
        if n_train + n_val >= n:
            n_val = max(1, n - n_train - 1) if n >= 3 else 0

        splits = {
            "train": valid_imgs[:n_train],
            "val": valid_imgs[n_train : n_train + n_val],
            "test": valid_imgs[n_train + n_val :],
        }

        cls_counts = {"raw_unique": n}
        for split_name, items in splits.items():
            dst = OUT_ROOT / split_name / clean_name
            dst.mkdir(parents=True, exist_ok=True)
            for idx, (src_path, img) in enumerate(items):
                processed, _, was_sharp = preprocess_opencv(img, size=224)
                if was_sharp:
                    summary["totals"]["sharpened"] += 1
                out_file = dst / f"{clean_name}_{idx:04d}.jpg"
                cv2.imwrite(str(out_file), processed, [cv2.IMWRITE_JPEG_QUALITY, 95])
            cls_counts[split_name] = len(items)
            summary["totals"][split_name] += len(items)

        summary["classes"][clean_name] = cls_counts

    OUT_ROOT.mkdir(parents=True, exist_ok=True)
    (OUT_ROOT / "provenance_cls.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    return summary


if __name__ == "__main__":
    result = prepare_dataset()
    print(json.dumps(result, indent=2))
