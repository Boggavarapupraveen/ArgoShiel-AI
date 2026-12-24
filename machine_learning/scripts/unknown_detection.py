"""
Unknown-aware rejection algorithms:
- Method A: Confidence-based rejection
- Method B: Feature-distance-based rejection (Cosine, Euclidean, optional Mahalanobis)
- Combined hybrid rejection
- Calibration and AUROC / AUPR / FPR@95TPR evaluation helpers
"""
from typing import Dict, Optional, Tuple
import numpy as np
from sklearn.metrics import auc, average_precision_score, roc_auc_score, roc_curve


def cosine_distance(vec: np.ndarray, proto: np.ndarray) -> float:
    denom = (np.linalg.norm(vec) * np.linalg.norm(proto)) + 1e-8
    return float(1.0 - np.dot(vec, proto) / denom)


def euclidean_distance(vec: np.ndarray, proto: np.ndarray) -> float:
    return float(np.linalg.norm(vec - proto))


def mahalanobis_distance(vec: np.ndarray, mean: np.ndarray, inv_cov: np.ndarray) -> float:
    diff = vec - mean
    return float(np.sqrt(max(0.0, float(diff.T @ inv_cov @ diff))))


def unknown_decision(
    confidence: float,
    feature_distance: Optional[float],
    conf_threshold: float = 0.55,
    uncertain_threshold: float = 0.35,
    distance_threshold: float = 0.45,
) -> Tuple[str, float]:
    dist_term = min(1.0, (feature_distance or 0.5) / max(distance_threshold, 1e-5) * 0.5)
    unknown_score = float(0.6 * (1.0 - confidence) + 0.4 * dist_term)
    if confidence >= conf_threshold and (feature_distance is None or feature_distance <= distance_threshold):
        return "known_pest", round(unknown_score, 4)
    if confidence < uncertain_threshold or (feature_distance is not None and feature_distance > distance_threshold * 1.25):
        return "unknown_insect", round(unknown_score, 4)
    return "uncertain_detection", round(unknown_score, 4)


def evaluate_unknown_metrics(y_true_is_unknown: np.ndarray, unknown_scores: np.ndarray) -> Dict[str, float]:
    """
    Positive class = Unknown insect (1)
    Negative class = Known pest (0)
    """
    auroc = float(roc_auc_score(y_true_is_unknown, unknown_scores))
    aupr = float(average_precision_score(y_true_is_unknown, unknown_scores))
    fpr, tpr, _ = roc_curve(y_true_is_unknown, unknown_scores)
    idx = int(np.argmin(np.abs(tpr - 0.95)))
    fpr_at_95 = float(fpr[idx])
    return {
        "auroc": round(auroc, 4),
        "aupr": round(aupr, 4),
        "fpr_at_95_tpr": round(fpr_at_95, 4),
        "roc_area_check": round(float(auc(fpr, tpr)), 4),
    }
