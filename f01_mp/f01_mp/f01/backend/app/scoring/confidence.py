"""
Confidence Scoring Module
=========================
Calculates a transparent, deterministic Confidence Score (0% - 100%) indicating
how strongly the available detection evidence and rule violations corroborate an alert.

Important Conceptual Distinction:
---------------------------------
- Anomaly Score: "How unusual is this record relative to baseline data distributions?"
- Confidence Score: "How strongly do the multi-source evidence (detector margin,
  triggered domain rules, feature deviation magnitudes, and optional cross-detector agreement)
  support this classification?"

Confidence Calculation Formula:
-------------------------------
Confidence =
    Detector Evidence Component (up to 35 pts)
  + Rule Violation Evidence Component (up to 40 pts)
  + Feature Deviation Magnitude Component (up to 15 pts)
  + Cross-Detector Agreement Bonus (up to 10 pts)
"""

from typing import Optional

def calculate_confidence_score(
    detector_anomaly_score: float,
    is_detector_anomaly: bool,
    num_triggered_rules: int,
    max_deviation_multiplier: float,
    detector_agreement: Optional[bool] = None
) -> float:
    """
    Computes deterministic confidence score (0.0 to 100.0%).
    """
    # 1. Detector Evidence (0 - 35 points)
    # If detector score > 50 (anomaly boundary), compute strength above threshold
    if detector_anomaly_score >= 50.0:
        excess = detector_anomaly_score - 50.0  # 0 to 50
        detector_pts = (excess / 50.0) * 35.0
    else:
        # Inlier confidence (how strongly it is normal)
        inlier_margin = 50.0 - detector_anomaly_score
        detector_pts = (inlier_margin / 50.0) * 35.0

    # 2. Rule Evidence (0 - 40 points)
    # 1 rule = 20 pts, 2 rules = 32 pts, 3+ rules = 40 pts
    if num_triggered_rules == 0:
        rule_pts = 0.0
    elif num_triggered_rules == 1:
        rule_pts = 22.0
    elif num_triggered_rules == 2:
        rule_pts = 33.0
    else:
        rule_pts = 40.0

    # 3. Feature Deviation Magnitude (0 - 15 points)
    # Scaled by how far max feature exceeded normal threshold (e.g., 2.0x -> 7.5 pts, 4.0x+ -> 15 pts)
    if max_deviation_multiplier > 1.0:
        dev_pts = min(15.0, (max_deviation_multiplier - 1.0) * 5.0)
    else:
        dev_pts = 0.0

    # 4. Cross-Detector Agreement Bonus (0 - 10 points)
    if detector_agreement is True:
        agreement_pts = 10.0
    elif detector_agreement is False:
        agreement_pts = 0.0
    else:
        # Neutral if secondary detector not evaluated
        agreement_pts = 5.0

    total_confidence = detector_pts + rule_pts + dev_pts + agreement_pts
    
    # Bound between 10.0% and 99.5% (to reflect transparent empirical heuristic)
    bounded_confidence = max(15.0, min(99.5, total_confidence))
    return round(bounded_confidence, 1)
