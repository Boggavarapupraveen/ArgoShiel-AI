"""Validate YOLO bounding-box label files (class_id in 0..9, normalized coords in [0, 1])."""
import argparse
from pathlib import Path
from typing import List


def validate_labels_dir(labels_dir: Path, num_classes: int = 10) -> List[str]:
    errors: List[str] = []
    for txt in sorted(labels_dir.rglob("*.txt")):
        lines = txt.read_text(encoding="utf-8").strip().splitlines()
        for line_no, line in enumerate(lines, start=1):
            parts = line.strip().split()
            if len(parts) != 5:
                errors.append(f"{txt}:{line_no}: expected 5 fields, got {len(parts)}")
                continue
            try:
                cls_id = int(parts[0])
                coords = [float(x) for x in parts[1:]]
            except ValueError:
                errors.append(f"{txt}:{line_no}: non-numeric values")
                continue
            if not (0 <= cls_id < num_classes):
                errors.append(f"{txt}:{line_no}: class_id {cls_id} out of range 0..{num_classes - 1}")
            if not all(0.0 <= c <= 1.0 for c in coords):
                errors.append(f"{txt}:{line_no}: normalized coordinates out of [0, 1]")
            if coords[2] <= 0 or coords[3] <= 0:
                errors.append(f"{txt}:{line_no}: width/height must be positive")
    return errors


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--labels-dir", type=Path, default=Path("machine_learning/dataset/labels"))
    parser.add_argument("--num-classes", type=int, default=10)
    args = parser.parse_args()
    errs = validate_labels_dir(args.labels_dir, args.num_classes)
    if errs:
        print(f"Found {len(errs)} label errors:")
        for e in errs[:25]:
            print(" -", e)
        raise SystemExit(1)
    print("All YOLO labels validated cleanly.")
