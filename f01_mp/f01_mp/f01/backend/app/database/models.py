"""
SQLAlchemy Database Models
==========================
Defines persistent schema for incoming enterprise records, generated alerts,
and deterministic explainability rule associations.
"""

from datetime import datetime
import uuid
import json
from sqlalchemy import (
    Column, Integer, String, Float, Boolean, DateTime,
    ForeignKey, Text, Index
)
from sqlalchemy.orm import relationship
from backend.app.database.database import Base

def generate_alert_id() -> str:
    """Generates unique, clean human-readable alert identifier (e.g. ALT-20260907-A1B2C3D4E5)."""
    return f"ALT-{datetime.utcnow().strftime('%Y%m%d')}-{uuid.uuid4().hex[:10].upper()}"

class EnterpriseRecordModel(Base):
    __tablename__ = "enterprise_records"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)
    
    # Telemetry and transactional metrics
    transaction_amount = Column(Float, nullable=True)
    transaction_frequency = Column(Integer, nullable=True)
    response_time = Column(Float, nullable=True)
    cpu_utilization = Column(Float, nullable=True)
    memory_utilization = Column(Float, nullable=True)
    error_rate = Column(Float, nullable=True)
    login_count = Column(Integer, nullable=True)
    request_volume = Column(Integer, nullable=True)
    network_volume = Column(Float, nullable=True)
    service = Column(String(100), nullable=True, index=True)
    status_code = Column(Integer, nullable=True)
    
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    alerts = relationship("AlertModel", back_populates="record", cascade="all, delete-orphan")


class AlertModel(Base):
    __tablename__ = "alerts"

    id = Column(String(50), primary_key=True, index=True, default=generate_alert_id)
    record_id = Column(Integer, ForeignKey("enterprise_records.id", ondelete="CASCADE"), nullable=True)
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)
    
    # Anomaly Detection & Scoring
    is_anomaly = Column(Boolean, default=False, index=True)
    anomaly_score = Column(Float, nullable=False)        # 0.0 - 100.0
    rule_score = Column(Float, default=0.0)             # 0.0 - 100.0
    confidence = Column(Float, nullable=False)           # 0.0 - 100.0 (%)
    priority_score = Column(Float, nullable=False)       # 0.0 - 100.0
    
    # Categorization & Workflow Status
    severity = Column(String(20), nullable=False, index=True)  # LOW, MEDIUM, HIGH, CRITICAL
    status = Column(String(20), default="NEW", index=True)     # NEW, ACKNOWLEDGED, RESOLVED
    detector_used = Column(String(50), default="isolation_forest")
    raw_decision_score = Column(Float, nullable=True)
    max_deviation_multiplier = Column(Float, default=1.0)
    
    # Natural Language Explainability & Snapshots
    human_readable_justification = Column(Text, nullable=False)
    input_snapshot = Column(Text, nullable=False)  # JSON string of the exact input record
    notes = Column(Text, nullable=True)            # Analyst investigation remarks
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    record = relationship("EnterpriseRecordModel", back_populates="alerts")
    triggered_rules = relationship("TriggeredRuleModel", back_populates="alert", cascade="all, delete-orphan")

    def get_input_dict(self):
        try:
            return json.loads(self.input_snapshot)
        except Exception:
            return {}


class TriggeredRuleModel(Base):
    __tablename__ = "triggered_rules"

    id = Column(Integer, primary_key=True, autoincrement=True)
    alert_id = Column(String(50), ForeignKey("alerts.id", ondelete="CASCADE"), nullable=False, index=True)
    
    rule_id = Column(String(80), nullable=False)
    rule_name = Column(String(120), nullable=False)
    feature_name = Column(String(80), nullable=False)
    actual_value = Column(Float, nullable=False)
    threshold_value = Column(Float, nullable=False)
    deviation_multiplier = Column(Float, nullable=False)
    severity_weight = Column(Float, default=1.0)
    description = Column(Text, nullable=False)

    # Relationship
    alert = relationship("AlertModel", back_populates="triggered_rules")


# Multi-column indexes for fast dashboard filtering
Index("idx_alert_severity_status", AlertModel.severity, AlertModel.status)
Index("idx_alert_timestamp_priority", AlertModel.timestamp.desc(), AlertModel.priority_score.desc())
