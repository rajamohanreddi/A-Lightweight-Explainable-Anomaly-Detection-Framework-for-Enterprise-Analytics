"""
Scoring, Severity, and Confidence Tests
=======================================
Unit tests for deterministic multi-factor scoring formulas.
"""

import pytest
from backend.app.scoring.severity import calculate_severity, AlertSeverity
from backend.app.scoring.confidence import calculate_confidence_score
from backend.app.scoring.priority import calculate_priority_score

def test_severity_tier_mapping():
    assert calculate_severity(10.0) == AlertSeverity.LOW
    assert calculate_severity(24.9) == AlertSeverity.LOW
    assert calculate_severity(25.0) == AlertSeverity.MEDIUM
    assert calculate_severity(49.0) == AlertSeverity.MEDIUM
    assert calculate_severity(50.0) == AlertSeverity.HIGH
    assert calculate_severity(74.9) == AlertSeverity.HIGH
    assert calculate_severity(75.0) == AlertSeverity.CRITICAL
    assert calculate_severity(98.5) == AlertSeverity.CRITICAL

def test_confidence_score_calculation():
    # Extreme anomaly with multiple corroborated rules
    high_conf = calculate_confidence_score(
        detector_anomaly_score=90.0,
        is_detector_anomaly=True,
        num_triggered_rules=3,
        max_deviation_multiplier=4.0,
        detector_agreement=True
    )
    assert 80.0 <= high_conf <= 100.0

    # Mild borderline case
    low_conf = calculate_confidence_score(
        detector_anomaly_score=51.0,
        is_detector_anomaly=True,
        num_triggered_rules=0,
        max_deviation_multiplier=1.0,
        detector_agreement=False
    )
    assert low_conf < high_conf
    assert 0.0 <= low_conf <= 100.0

def test_priority_composite_score():
    # 50% detector (90) + 30% rules (80) + 20% deviation (3.0x -> 50 pts)
    # Expected approx: 0.5*90 + 0.3*80 + 0.2*50 = 45 + 24 + 10 = 79.0
    priority = calculate_priority_score(
        detector_anomaly_score=90.0,
        rule_composite_score=80.0,
        max_deviation_multiplier=3.0,
        weight_detector=0.50,
        weight_rules=0.30,
        weight_deviation=0.20
    )
    assert 70.0 <= priority <= 85.0
