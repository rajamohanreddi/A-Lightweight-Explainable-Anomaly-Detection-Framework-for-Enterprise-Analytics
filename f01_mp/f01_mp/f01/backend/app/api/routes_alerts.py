"""
Alerts Management API Routes
============================
Endpoints for querying, inspecting, and updating the lifecycle status of generated alerts.
"""

from typing import Optional
import json
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from backend.app.database.database import get_db
from backend.app.database.repositories import AlertRepository
from backend.app.database.models import AlertModel
from backend.app.schemas.alert import AlertResponse, AlertListResponse, AlertStatusUpdate, TriggeredRuleSchema

router = APIRouter(prefix="/alerts", tags=["Alerts Management"])

def _model_to_response(alert: AlertModel) -> AlertResponse:
    rules = [
        TriggeredRuleSchema(
            id=r.id,
            rule_id=r.rule_id,
            rule_name=r.rule_name,
            feature_name=r.feature_name,
            actual_value=r.actual_value,
            threshold_value=r.threshold_value,
            deviation_multiplier=r.deviation_multiplier,
            severity_weight=r.severity_weight,
            description=r.description
        )
        for r in alert.triggered_rules
    ]
    
    input_data = {}
    if alert.input_snapshot:
        try:
            input_data = json.loads(alert.input_snapshot)
        except Exception:
            input_data = {}

    return AlertResponse(
        id=alert.id,
        timestamp=alert.timestamp,
        is_anomaly=alert.is_anomaly,
        anomaly_score=alert.anomaly_score,
        rule_score=alert.rule_score,
        confidence=alert.confidence,
        priority_score=alert.priority_score,
        severity=alert.severity,
        status=alert.status,
        detector_used=alert.detector_used,
        max_deviation_multiplier=alert.max_deviation_multiplier,
        human_readable_justification=alert.human_readable_justification,
        triggered_rules=rules,
        input_data=input_data,
        notes=alert.notes,
        created_at=alert.created_at,
        updated_at=alert.updated_at
    )

@router.get(
    "",
    response_model=AlertListResponse,
    summary="List Alerts with Filtering and Pagination",
    description="Retrieve paginated alerts sorted by priority score and recency. Supports filtering by severity, status, and free-text search."
)
def list_alerts(
    skip: int = Query(0, ge=0, description="Offset"),
    limit: int = Query(50, ge=1, le=200, description="Page limit"),
    severity: Optional[str] = Query(None, description="Filter by severity: LOW, MEDIUM, HIGH, CRITICAL"),
    status: Optional[str] = Query(None, description="Filter by status: NEW, ACKNOWLEDGED, RESOLVED"),
    is_anomaly: Optional[bool] = Query(None, description="Filter by anomaly flag"),
    search: Optional[str] = Query(None, description="Search keyword in ID or explanation"),
    db: Session = Depends(get_db)
):
    alerts, total = AlertRepository.get_alerts(
        db=db,
        skip=skip,
        limit=limit,
        severity=severity,
        status=status,
        is_anomaly=is_anomaly,
        search=search
    )
    return AlertListResponse(
        total=total,
        skip=skip,
        limit=limit,
        alerts=[_model_to_response(a) for a in alerts]
    )

@router.get(
    "/{alert_id}",
    response_model=AlertResponse,
    summary="Get Detailed Alert Inspection",
    description="Retrieve complete explainability breakdown, individual rule deviations, and raw input telemetry snapshot for a specific alert."
)
def get_alert(
    alert_id: str,
    db: Session = Depends(get_db)
):
    alert = AlertRepository.get_alert_by_id(db, alert_id)
    if not alert:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Alert with ID '{alert_id}' was not found."
        )
    return _model_to_response(alert)

@router.patch(
    "/{alert_id}/status",
    response_model=AlertResponse,
    summary="Update Alert Status & Analyst Notes",
    description="Allows security/operations analysts to transition alert status (NEW -> ACKNOWLEDGED -> RESOLVED) and record investigation findings."
)
def update_status(
    alert_id: str,
    payload: AlertStatusUpdate,
    db: Session = Depends(get_db)
):
    valid_statuses = ["NEW", "ACKNOWLEDGED", "RESOLVED"]
    if payload.status.upper() not in valid_statuses:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid status '{payload.status}'. Must be one of: {valid_statuses}"
        )
    
    updated_alert = AlertRepository.update_alert_status(
        db=db,
        alert_id=alert_id,
        new_status=payload.status,
        notes=payload.notes
    )
    if not updated_alert:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Alert with ID '{alert_id}' was not found."
        )
    return _model_to_response(updated_alert)
