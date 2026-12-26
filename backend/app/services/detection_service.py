import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
import cv2
import numpy as np
from ..core.config import settings

# Maps trained archive folder class names -> (Common Name, Scientific Name, DB class_index)
ARCHIVE_CLS_MAP: Dict[str, Tuple[str, str, int]] = {
    "green_leafhopper": ("Green Leafhopper", "Nephotettix virescens", 10),
    "planthopper": ("Brown Planthopper", "Nilaparvata lugens", 2),
    "rice_bug": ("Rice Bug", "Leptocorisa acuta", 11),
    "rice_leaf_roller": ("Rice Leaf Folder", "Cnaphalocrocis medinalis", 9),
    "rice_stem_borer": ("Rice Yellow Stem Borer", "Scirpophaga incertulas", 5),
}

KNOWN_CLASSES = [
    ("Fall Armyworm", "Spodoptera frugiperda"),
    ("Cotton Bollworm", "Helicoverpa armigera"),
    ("Brown Planthopper", "Nilaparvata lugens"),
    ("Whitefly", "Bemisia tabaci"),
    ("Cotton Aphid", "Aphis gossypii"),
    ("Rice Yellow Stem Borer", "Scirpophaga incertulas"),
    ("Diamondback Moth", "Plutella xylostella"),
    ("Onion Thrips", "Thrips tabaci"),
    ("Red Cotton Bug", "Dysdercus koenigii"),
    ("Rice Leaf Folder", "Cnaphalocrocis medinalis"),
]


class UnknownAwareDetector:
    """
    Implements the AgroShield AI handwritten architecture pipeline:
      1. Image upload
      2. OpenCV preprocessing: Laplacian variance blur check -> sharpen if blurry -> resize
      3. YOLO inference (trained archive cls model `agroshield_yolo_cls.pt` or detection model `yolov8n_agroshield.pt`)
         + bounding box draw + confidence score + cosine prototype feature distance
      4. Known vs Unknown rejection decision + pest severity estimation
      5. Structured JSON result
    """

    def __init__(self) -> None:
        self.det_weights_path = Path(settings.MODEL_WEIGHTS_PATH)
        self.cls_weights_path = Path("machine_learning/weights/agroshield_yolo_cls.pt")
        self.cls_prototypes_path = Path("machine_learning/weights/cls_prototypes.npz")
        self.model = None
        self.cls_model = None
        self.cls_prototypes: Dict[str, np.ndarray] = {}
        self.is_demo_mode = True
        self.model_version = "demo-contour-proposal-v1 (untrained weights)"
        self._load_model()

    def _load_model(self) -> None:
        # 1. Prefer trained archive YOLO classification model if present
        if self.cls_weights_path.exists():
            try:
                from ultralytics import YOLO

                self.cls_model = YOLO(str(self.cls_weights_path))
                self.is_demo_mode = False
                self.model_version = f"agroshield-yolo-cls ({self.cls_weights_path.name})"
                if self.cls_prototypes_path.exists():
                    data = np.load(str(self.cls_prototypes_path), allow_pickle=True)
                    self.cls_prototypes = {k: data[k] for k in data.files}
                return
            except Exception:
                self.cls_model = None

        # 2. Fallback to detection weights if present
        if self.det_weights_path.exists():
            try:
                from ultralytics import YOLO

                self.model = YOLO(str(self.det_weights_path))
                self.is_demo_mode = False
                self.model_version = f"yolov8n-unknown-aware ({self.det_weights_path.name})"
            except Exception:
                self.model = None
                self.is_demo_mode = True

    @staticmethod
    def _extract_embedding(image: np.ndarray) -> np.ndarray:
        resized = cv2.resize(image, (128, 128))
        hsv = cv2.cvtColor(resized, cv2.COLOR_BGR2HSV)
        hist_h = cv2.calcHist([hsv], [0], None, [16], [0, 180]).flatten()
        hist_s = cv2.calcHist([hsv], [1], None, [16], [0, 256]).flatten()
        hist_v = cv2.calcHist([hsv], [2], None, [16], [0, 256]).flatten()
        vec = np.concatenate([hist_h, hist_s, hist_v]).astype(np.float32)
        return vec / (np.linalg.norm(vec) + 1e-8)

    @staticmethod
    def _cosine_distance(a: np.ndarray, b: np.ndarray) -> float:
        return float(1.0 - np.dot(a, b) / ((np.linalg.norm(a) * np.linalg.norm(b)) + 1e-8))

    @staticmethod
    def _preprocess_opencv(image: np.ndarray, blur_threshold: float = 80.0) -> Tuple[np.ndarray, float, bool]:
        """Step 2: OpenCV Laplacian variance check -> sharpen if blurry."""
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        lap_var = float(cv2.Laplacian(gray, cv2.CV_64F).var())
        sharpened = False
        out = image
        if lap_var < blur_threshold:
            kernel = np.array([[0, -1, 0], [-1, 5, -1], [0, -1, 0]], dtype=np.float32)
            out = cv2.filter2D(image, -1, kernel)
            sharpened = True
        return out, round(lap_var, 2), sharpened

    @staticmethod
    def _estimate_insect_box(image: np.ndarray) -> List[float]:
        """Find primary salient region via OpenCV contours for visual bounding box overlay."""
        h, w = image.shape[:2]
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        edges = cv2.Canny(cv2.GaussianBlur(gray, (5, 5), 0), 40, 140)
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9))
        closed = cv2.morphologyEx(edges, cv2.MORPH_CLOSE, kernel)
        contours, _ = cv2.findContours(closed, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        valid = [c for c in contours if 0.01 * w * h <= cv2.contourArea(c) <= 0.90 * w * h]
        if valid:
            largest = max(valid, key=cv2.contourArea)
            x, y, bw, bh = cv2.boundingRect(largest)
            return [float(x), float(y), float(x + bw), float(y + bh)]
        return [float(w * 0.1), float(h * 0.1), float(w * 0.9), float(h * 0.9)]

    @staticmethod
    def _estimate_severity(bbox: List[float], img_shape: Tuple[int, ...]) -> str:
        h, w = img_shape[:2]
        box_area = max(0.0, (bbox[2] - bbox[0]) * (bbox[3] - bbox[1]))
        ratio = box_area / max(float(h * w), 1.0)
        if ratio < 0.12:
            return "Low"
        if ratio < 0.35:
            return "Moderate"
        return "High"

    def _decide(self, confidence: float, feature_distance: Optional[float]) -> Tuple[str, float]:
        conf_thr = settings.CONFIDENCE_THRESHOLD
        uncertain_thr = settings.UNCERTAIN_THRESHOLD
        dist_thr = settings.FEATURE_DISTANCE_THRESHOLD

        dist_component = min(1.0, (feature_distance or 0.5) / max(dist_thr, 1e-5) * 0.5)
        unknown_score = round(float(0.6 * (1.0 - confidence) + 0.4 * dist_component), 4)

        if confidence >= conf_thr and (feature_distance is None or feature_distance <= dist_thr):
            return "known_pest", unknown_score
        if confidence < uncertain_thr or (feature_distance is not None and feature_distance > dist_thr * 1.25):
            return "unknown_insect", unknown_score
        return "uncertain_detection", unknown_score

    def _draw_annotations(self, image: np.ndarray, detections: List[Dict[str, Any]], output_path: Path) -> None:
        annotated = image.copy()
        for det in detections:
            x1, y1, x2, y2 = [int(v) for v in det["bbox"]]
            is_known = det["decision_state"] == "known_pest"
            color = (34, 197, 94) if is_known else (11, 158, 245)  # Green vs Amber (BGR)
            cv2.rectangle(annotated, (x1, y1), (x2, y2), color, 3)
            label_txt = f"{det['label']} ({det['confidence'] * 100:.1f}%)"
            (tw, th), _ = cv2.getTextSize(label_txt, cv2.FONT_HERSHEY_SIMPLEX, 0.6, 2)
            cv2.rectangle(annotated, (x1, max(0, y1 - th - 12)), (x1 + tw + 10, y1), color, -1)
            cv2.putText(annotated, label_txt, (x1 + 5, max(16, y1 - 6)), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        cv2.imwrite(str(output_path), annotated)

    def detect(self, image_path: Path, annotated_output_path: Path, filename_hint: str = "") -> Dict[str, Any]:
        # Hot-reload trained weights if just created without needing manual restart
        if self.cls_model is None and self.cls_weights_path.exists():
            self._load_model()

        start = time.perf_counter()
        raw_image = cv2.imread(str(image_path))
        if raw_image is None:
            raise ValueError("Unable to decode image file. Please upload a valid JPG, PNG, or WebP image.")

        # Step 2: OpenCV Preprocessing (Laplacian variance blur check + optional sharpening)
        processed_img, lap_var, was_sharpened = self._preprocess_opencv(raw_image)
        prep_note = f"OpenCV Laplacian variance={lap_var} ({'sharpened' if was_sharpened else 'sharp'})."

        detections: List[Dict[str, Any]] = []

        if self.cls_model is not None and not self.is_demo_mode:
            # Step 3: Trained YOLO classification + cosine prototype feature distance + bbox overlay
            resized_224 = cv2.resize(processed_img, (224, 224))
            res = self.cls_model.predict(source=resized_224, imgsz=224, verbose=False)[0]
            top_idx = int(res.probs.top1)
            raw_cls_name = res.names[top_idx]
            conf = float(res.probs.top1conf)

            common, sci, db_cls_idx = ARCHIVE_CLS_MAP.get(raw_cls_name, (raw_cls_name.replace("_", " ").title(), None, None))

            dist = None
            if raw_cls_name in self.cls_prototypes:
                emb = self._extract_embedding(processed_img)
                dist = round(self._cosine_distance(emb, self.cls_prototypes[raw_cls_name]), 4)

            bbox = self._estimate_insect_box(processed_img)
            severity = self._estimate_severity(bbox, processed_img.shape)
            state, unk_score = self._decide(conf, dist)

            detections.append(
                {
                    "class_index": db_cls_idx if state == "known_pest" else None,
                    "label": common if state == "known_pest" else ("Unknown Insect" if state == "unknown_insect" else f"Uncertain ({common})"),
                    "scientific_name": sci if state == "known_pest" else None,
                    "decision_state": state,
                    "confidence": round(conf, 4),
                    "unknown_score": unk_score,
                    "feature_distance": dist,
                    "severity": severity,
                    "bbox": bbox,
                }
            )
        else:
            # Unloaded weights fallback: contour proposal in explicit demonstration mode
            gray = cv2.cvtColor(processed_img, cv2.COLOR_BGR2GRAY)
            if float(np.std(gray)) >= 8.0:
                bbox = self._estimate_insect_box(processed_img)
                state, unk_score = self._decide(0.42, 0.58)
                detections.append(
                    {
                        "class_index": None,
                        "label": "Unknown Insect" if state == "unknown_insect" else "Uncertain Insect",
                        "scientific_name": None,
                        "decision_state": state,
                        "confidence": 0.42,
                        "unknown_score": unk_score,
                        "feature_distance": 0.58,
                        "severity": self._estimate_severity(bbox, processed_img.shape),
                        "bbox": bbox,
                    }
                )

        self._draw_annotations(processed_img, detections, annotated_output_path)
        latency_ms = round((time.perf_counter() - start) * 1000.0, 2)

        if not detections:
            overall_state = "no_insect_detected"
            explanation = f"{prep_note} No insect region detected."
        else:
            d0 = detections[0]
            overall_state = d0["decision_state"]
            if overall_state == "known_pest":
                explanation = (
                    f"{prep_note} Identified as {d0['label']} (confidence {d0['confidence']*100:.1f}%, "
                    f"feature distance {d0['feature_distance'] if d0['feature_distance'] is not None else 'N/A'}, "
                    f"estimated severity: {d0['severity']})."
                )
            elif overall_state == "unknown_insect":
                explanation = (
                    f"{prep_note} Unknown or unseen insect detected (confidence {d0['confidence']*100:.1f}%, "
                    f"feature distance {d0['feature_distance']}). No pesticide advice provided; expert referral recommended."
                )
            else:
                explanation = (
                    f"{prep_note} Uncertain detection (confidence {d0['confidence']*100:.1f}%). "
                    "Please retake a clearer daylight photo or request expert verification."
                )

        if self.is_demo_mode:
            explanation = f"[DEMONSTRATION MODE — Trained YOLO weights not loaded] {explanation}"

        return {
            "decision_state": overall_state,
            "inference_latency_ms": latency_ms,
            "model_version": self.model_version,
            "is_demo_mode": self.is_demo_mode,
            "insect_count": len(detections),
            "explanation": explanation,
            "objects": detections,
        }


detector_service = UnknownAwareDetector()
