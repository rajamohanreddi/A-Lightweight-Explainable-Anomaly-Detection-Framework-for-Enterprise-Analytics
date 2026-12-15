"""
Database Persistence & Repository Tests
=======================================
Unit tests for SQLAlchemy models, repository operations, status updates,
and dashboard metric aggregations using an in-memory SQLite database.
"""

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from backend.app.database.database import Base
from backend.app.database.repositories import AlertRepository
from backend.app.database.models import AlertModel

@pytest.fixture
def db_session():
    engine = create_engine("sqlite:///:memory:", connect_args={"check_same_thread": False})
    Base.metadata.create_all(bind=engine)
    Session = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    session = Session()
    try:
        yield session
    finally:
        session.close()

def test_create_and_retrieve_alert(db_session):
    record_dict = {
        "transaction_amount": 4200.0,
        "cpu_utilization": 94.0,
        "service": "payment-gateway"
    }
    rules = [
        {
            "rule_id": "HIGH_TRANSACTION_AMOUNT",
            "rule_name": "High Transaction Amount",
            "feature_name": "transaction_amount",
            "actual_value": 4200.0,
            "threshold_value": 1000.0,
            "deviation_multiplier": 4.2,
            "severity_weight": 0.9,
            "description": "transaction amount ($4,200.00) is 4.2x above normal threshold"
        }
    ]

    alert = AlertRepository.create_alert_with_record(
        db=db_session,
        record_dict=record_dict,
        is_anomaly=True,
        anomaly_score=88.5,
        rule_score=85.0,
        confidence=92.0,
        priority_score=87.2,
        severity="CRITICAL",
        detector_used="isolation_forest",
        raw_decision_score=-0.18,
        max_deviation_multiplier=4.2,
        justification="Anomaly detected because transaction amount ($4,200.00) is 4.2x above normal threshold.",
        rule_details=rules
    )

    assert alert.id.startswith("ALT-")
    assert alert.severity == "CRITICAL"
    assert alert.status == "NEW"

    # Query from DB
    retrieved = AlertRepository.get_alert_by_id(db_session, alert.id)
    assert retrieved is not None
    assert len(retrieved.triggered_rules) == 1
    assert retrieved.triggered_rules[0].rule_id == "HIGH_TRANSACTION_AMOUNT"

def test_alert_status_workflow(db_session):
    record_dict = {"transaction_amount": 100.0}
    alert = AlertRepository.create_alert_with_record(
        db=db_session,
        record_dict=record_dict,
        is_anomaly=False,
        anomaly_score=20.0,
        rule_score=0.0,
        confidence=80.0,
        priority_score=15.0,
        severity="LOW",
        detector_used="isolation_forest",
        raw_decision_score=0.15,
        max_deviation_multiplier=1.0,
        justification="Operational telemetry within normal limits.",
        rule_details=[]
    )

    updated = AlertRepository.update_alert_status(
        db=db_session,
        alert_id=alert.id,
        new_status="RESOLVED",
        notes="False positive verified by operator."
    )
    assert updated.status == "RESOLVED"
    assert updated.notes == "False positive verified by operator."
