"""Blur detection using OpenCV Variance of Laplacian."""
import cv2
import numpy as np


def calculate_blur_score(image: np.ndarray, blur_threshold: float = 80.0, severe_blur_threshold: float = 25.0) -> dict:
    """
    Calculate image sharpness via cv2.Laplacian(gray, cv2.CV_64F).var().
    Returns blur_score, quality_status ('acceptable' | 'soft_blur' | 'too_blurry'), and needs_sharpening.
    """
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY) if len(image.shape) == 3 else image
    score = round(float(cv2.Laplacian(gray, cv2.CV_64F).var()), 2)

    if score < severe_blur_threshold:
        status = "too_blurry"
        warning = "Image is too blurry. Please upload a clearer, steady close-up photo in natural daylight."
        needs_sharpening = True
    elif score < blur_threshold:
        status = "soft_blur"
        warning = "Image is slightly soft; gentle OpenCV sharpening was applied."
        needs_sharpening = True
    else:
        status = "acceptable"
        warning = None
        needs_sharpening = False

    return {
        "blur_score": score,
        "quality_status": status,
        "needs_sharpening": needs_sharpening,
        "warning": warning,
    }
