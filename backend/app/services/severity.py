"""Rule-based indicative pest severity estimation module."""
from typing import List, Tuple


def estimate_severity(
    insect_count: int,
    bboxes: List[List[float]],
    image_shape: Tuple[int, ...],
    low_area_threshold: float = 0.12,
    high_area_threshold: float = 0.35,
) -> dict:
    """
    Estimates indicative pest severity ('LOW' | 'MEDIUM' | 'HIGH') from insect count
    and relative bounding-box area coverage. Always includes an indicative disclaimer.
    """
    if insect_count <= 0 or not bboxes:
        return {
            "level": "NONE",
            "insect_count": 0,
            "relative_area_pct": 0.0,
            "basis": "No insect regions detected in the uploaded image.",
            "disclaimer": "Image-based severity is indicative only and must not be treated as confirmed field infestation.",
        }

    h, w = image_shape[:2]
    img_area = max(float(h * w), 1.0)
    total_box_area = sum(max(0.0, (b[2] - b[0]) * (b[3] - b[1])) for b in bboxes)
    ratio = min(1.0, total_box_area / img_area)
    area_pct = round(ratio * 100.0, 1)

    if insect_count >= 4 or ratio >= high_area_threshold:
        level = "HIGH"
        reason = f"High relative bounding-box coverage ({area_pct}%) and/or multiple insects detected ({insect_count})."
    elif insect_count >= 2 or ratio >= low_area_threshold:
        level = "MEDIUM"
        reason = f"Moderate relative bounding-box coverage ({area_pct}%) with {insect_count} insect(s) detected."
    else:
        level = "LOW"
        reason = f"Low relative bounding-box coverage ({area_pct}%) with {insect_count} insect detected."

    return {
        "level": level,
        "insect_count": insect_count,
        "relative_area_pct": area_pct,
        "basis": reason,
        "disclaimer": "Image-based severity is indicative only and must not be treated as confirmed field infestation.",
    }
