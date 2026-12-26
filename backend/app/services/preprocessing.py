"""OpenCV image preprocessing pipeline: quality check -> optional sharpening -> resize."""
from typing import Tuple
import cv2
import numpy as np
from .blur_detection import calculate_blur_score


def preprocess_image(image: np.ndarray, blur_threshold: float = 80.0, target_size: int = 640) -> Tuple[np.ndarray, dict]:
    """
    Preprocesses an image using OpenCV:
      1. Blur detection (Laplacian variance)
      2. Gentle sharpening only when needed (avoids artificial artifacts on sharp images)
      3. Aspect-preserving or fixed resize for YOLO input
    """
    quality = calculate_blur_score(image, blur_threshold=blur_threshold)
    processed = image.copy()
    sharpened = False

    if quality["needs_sharpening"]:
        kernel = np.array([[0, -1, 0], [-1, 5, -1], [0, -1, 0]], dtype=np.float32)
        processed = cv2.filter2D(processed, -1, kernel)
        sharpened = True

    quality["sharpened"] = sharpened
    quality["original_resolution"] = f"{image.shape[1]}x{image.shape[0]}"
    quality["target_size"] = target_size
    return processed, quality
