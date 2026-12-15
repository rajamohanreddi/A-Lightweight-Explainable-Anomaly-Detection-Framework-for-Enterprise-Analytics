"""
Alert Prioritization & Composite Scoring Module
===============================================
Computes the holistic Priority Score (0–100) combining the unsupervised ML detector
anomaly score, deterministic rule violation severity, and statistical feature deviation.

Formula:
--------
Priority Score =
    (w_detector * Anomaly_Score)
  + (w_rules * Rule_Severity_Score)
  + (w_deviation * Feature_Deviation_Score)

Default Configurable Weights:
  - w_detector  = 0.50 (50%)
  - w_rules     = 0.30 (30%)
  - w_deviation = 0.20 (20%)
"""

from typing import Optional
from backend.app.config import settings

def calculate_priority_score(
    detector_anomaly_score: float,
    rule_composite_score: float,
    max_deviation_multiplier: float,
    weight_detector: Optional[float] = None,
    weight_rules: Optional[float] = None,
    weight_deviation: Optional[float] = None
) -> float:
    """
    Computes calibrated composite priority score (0.0 to 100.0).
    """
    w_det = weight_detector if weight_detector is not None else settings.WEIGHT_DETECTOR
    w_rul = weight_rules if weight_rules is not None else settings.WEIGHT_RULES
    w_dev = weight_deviation if weight_deviation is not None else settings.WEIGHT_DEVIATION

    # Normalize weights if custom values don't sum to 1.0
    total_w = w_det + w_rul + w_dev
    if total_w > 0:
        w_det /= total_w
        w_rul /= total_w
        w_dev /= total_w

    # Feature deviation score: max_dev of 1.0x -> 0 pts, 2.0x -> 25 pts, 5.0x+ -> 100 pts
    if max_deviation_multiplier > 1.0:
        dev_score = min(100.0, (max_deviation_multiplier - 1.0) * 25.0)
    else:
        dev_score = 0.0

    raw_priority = (
        (w_det * detector_anomaly_score) +
        (w_rul * rule_composite_score) +
        (w_dev * dev_score)
    )

    priority = max(0.0, min(100.0, raw_priority))
    return round(priority, 1)
