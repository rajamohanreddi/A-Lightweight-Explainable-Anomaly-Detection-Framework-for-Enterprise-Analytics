"""
Alert and Explanation Schemas
=============================
Pydantic schemas for structured explainability outputs, alert responses,
and status update workflows.
"""

from typing import List, Dict, Any, Optional
from datetime import datetime
from pydantic import BaseModel, Field, ConfigDict

class TriggeredRuleSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: Optional[int] = None
    rule_id: str
    rule_name: str
    feature_name: str
    actual_value: float
    threshold_value: float
    deviation_multiplier: float
    severity_weight: float
    description: str

class AlertResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    timestamp: datetime
    is_anomaly: bool
    anomaly_score: float = Field(..., description="Calibrated ML detector score (0-100)")
    rule_score: float = Field(..., description="Rule violation severity score (0-100)")
    confidence: float = Field(..., description="Multi-evidence confidence score (0-100%)")
    priority_score: float = Field(..., description="Weighted composite priority score (0-100)")
    severity: str = Field(..., description="LOW, MEDIUM, HIGH, or CRITICAL")
    status: str = Field(..., description="NEW, ACKNOWLEDGED, or RESOLVED")
    detector_used: str
    max_deviation_multiplier: float
    human_readable_justification: str
    triggered_rules: List[TriggeredRuleSchema] = []
    input_data: Optional[Dict[str, Any]] = None
    notes: Optional[str] = None
    created_at: datetime
    updated_at: Optional[datetime] = None

class AlertListResponse(BaseModel):
    total: int
    skip: int
    limit: int
    alerts: List[AlertResponse]

class AlertStatusUpdate(BaseModel):
    status: str = Field(..., description="Target status: NEW, ACKNOWLEDGED, or RESOLVED")
    notes: Optional[str] = Field(None, description="Analyst review notes or investigation remarks")
