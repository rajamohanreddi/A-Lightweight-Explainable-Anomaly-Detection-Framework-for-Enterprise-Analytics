"""
Deterministic Rule Engine & Justification Tests
===============================================
Unit tests for single rule triggers, deviation multipliers, multi-rule synthesis,
and human-readable justification formatting without black-box methods.
"""

import pytest
from backend.app.rules.rule_config import RuleThresholds
from backend.app.rules.rule_engine import RuleEngine

@pytest.fixture
def custom_rule_engine():
    thresholds = RuleThresholds(
        transaction_amount_max=1000.0,
        transaction_frequency_max=5.0,
        response_time_max=300.0,
        cpu_utilization_max=80.0,
        memory_utilization_max=80.0,
        error_rate_max=5.0,
        login_count_max=10.0,
        request_volume_max=500.0,
        network_volume_max=3000.0
    )
    return RuleEngine(thresholds=thresholds)

def test_normal_record_no_triggered_rules(custom_rule_engine):
    record = {
        "transaction_amount": 150.0,
        "transaction_frequency": 2,
        "response_time": 90.0,
        "cpu_utilization": 30.0,
        "memory_utilization": 45.0,
        "error_rate": 0.5,
        "login_count": 2,
        "request_volume": 120,
        "network_volume": 800.0,
        "status_code": 200
    }
    result = custom_rule_engine.evaluate_record(record)
    assert not result.has_triggered_rules
    assert len(result.triggered_rules) == 0
    assert result.composite_rule_score == 0.0
    assert "within established statistical baseline" in result.human_readable_justification

def test_high_transaction_amount_rule_and_deviation(custom_rule_engine):
    record = {
        "transaction_amount": 3500.0,  # 3.5x threshold of 1000.0
        "response_time": 100.0,
        "cpu_utilization": 25.0
    }
    result = custom_rule_engine.evaluate_record(record)
    assert result.has_triggered_rules
    assert "HIGH_TRANSACTION_AMOUNT" in result.triggered_rules
    assert result.max_deviation_multiplier == 3.5
    assert "$3,500.00" in result.human_readable_justification
    assert "3.5x" in result.human_readable_justification

def test_multiple_simultaneous_rules_synthesis(custom_rule_engine):
    record = {
        "transaction_amount": 4000.0,   # 4.0x
        "cpu_utilization": 96.0,        # 1.2x (above 80%)
        "error_rate": 20.0,             # 4.0x (above 5%)
        "status_code": 500
    }
    result = custom_rule_engine.evaluate_record(record)
    assert result.has_triggered_rules
    assert len(result.triggered_rules) >= 3
    assert "HIGH_TRANSACTION_AMOUNT" in result.triggered_rules
    assert "HIGH_CPU_UTILIZATION" in result.triggered_rules
    assert "HIGH_ERROR_RATE" in result.triggered_rules
    assert "SERVER_FAULT_STATUS" in result.triggered_rules
    assert "MULTI_LAYER_SYSTEM_STRESS" in result.triggered_rules
    
    # Verify justification contains grounded evidence
    justification = result.human_readable_justification
    assert "transaction amount" in justification.lower()
    assert "cpu utilization" in justification.lower()
    assert "error rate" in justification.lower()
    assert result.composite_rule_score >= 75.0
