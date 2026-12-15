"""
Dashboard & Demo API Routes
===========================
Endpoints for summary KPI aggregation, chart telemetry feeds, and interactive demo triggers.
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
import random

from backend.app.database.database import get_db
from backend.app.database.repositories import AlertRepository
from backend.app.schemas.dashboard import DashboardStatsResponse
from backend.app.services.analysis_service import AnalysisService

router = APIRouter(tags=["Dashboard & Telemetry"])

@router.get(
    "/dashboard/stats",
    response_model=DashboardStatsResponse,
    summary="Get Aggregated Dashboard KPIs and Chart Series",
    description="Returns total processed records, severity distribution, top triggered rules, average scores, and recent timeline points for dashboard visualization."
)
def get_dashboard_stats(db: Session = Depends(get_db)):
    try:
        summary = AlertRepository.get_dashboard_summary(db)
        return summary
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error computing dashboard statistics: {str(e)}"
        )

@router.post(
    "/demo/seed-anomalies",
    summary="Generate Live Demo Telemetry Anomalies",
    description="Injects a curated sequence of realistic multi-layer enterprise anomalies into the running pipeline for live presentation and viva demonstration."
)
def seed_demo_anomalies(db: Session = Depends(get_db)):
    """
    Generates 5 distinct realistic enterprise anomalies and 3 normal records
    through the actual detection and explainability pipeline.
    """
    service = AnalysisService.get_instance()
    
    demo_scenarios = [
        {
            "name": "Extreme High-Value Transaction Spike",
            "record": {
                "timestamp": datetime.utcnow() - timedelta(minutes=15),
                "transaction_amount": 9450.00,
                "transaction_frequency": 18,
                "response_time": 120.0,
                "cpu_utilization": 38.0,
                "memory_utilization": 52.0,
                "error_rate": 0.2,
                "login_count": 4,
                "request_volume": 220,
                "network_volume": 1200.0,
                "service": "payment-gateway",
                "status_code": 200
            }
        },
        {
            "name": "Host Infrastructure Saturation",
            "record": {
                "timestamp": datetime.utcnow() - timedelta(minutes=12),
                "transaction_amount": 140.0,
                "transaction_frequency": 2,
                "response_time": 450.0,
                "cpu_utilization": 98.4,
                "memory_utilization": 96.2,
                "error_rate": 2.1,
                "login_count": 3,
                "request_volume": 280,
                "network_volume": 1600.0,
                "service": "order-service",
                "status_code": 200
            }
        },
        {
            "name": "Severe Application Timeout & Error Spike",
            "record": {
                "timestamp": datetime.utcnow() - timedelta(minutes=9),
                "transaction_amount": 85.0,
                "transaction_frequency": 3,
                "response_time": 3850.0,
                "cpu_utilization": 72.0,
                "memory_utilization": 68.0,
                "error_rate": 28.5,
                "login_count": 5,
                "request_volume": 310,
                "network_volume": 1400.0,
                "service": "inventory-service",
                "status_code": 503
            }
        },
        {
            "name": "Credential Velocity / DDoS Surge",
            "record": {
                "timestamp": datetime.utcnow() - timedelta(minutes=5),
                "transaction_amount": 0.0,
                "transaction_frequency": 0,
                "response_time": 180.0,
                "cpu_utilization": 64.0,
                "memory_utilization": 58.0,
                "error_rate": 6.5,
                "login_count": 88,
                "request_volume": 4200,
                "network_volume": 18500.0,
                "service": "auth-service",
                "status_code": 401
            }
        },
        {
            "name": "Multi-Layer Compound System Failure",
            "record": {
                "timestamp": datetime.utcnow() - timedelta(minutes=2),
                "transaction_amount": 5600.0,
                "transaction_frequency": 14,
                "response_time": 2400.0,
                "cpu_utilization": 96.5,
                "memory_utilization": 94.0,
                "error_rate": 32.0,
                "login_count": 42,
                "request_volume": 3400,
                "network_volume": 15000.0,
                "service": "payment-gateway",
                "status_code": 500
            }
        },
        # Normal baseline samples
        {
            "name": "Normal Operational Baseline A",
            "record": {
                "timestamp": datetime.utcnow() - timedelta(minutes=1),
                "transaction_amount": 95.0,
                "transaction_frequency": 2,
                "response_time": 85.0,
                "cpu_utilization": 28.0,
                "memory_utilization": 42.0,
                "error_rate": 0.1,
                "login_count": 3,
                "request_volume": 160,
                "network_volume": 750.0,
                "service": "payment-gateway",
                "status_code": 200
            }
        },
        {
            "name": "Normal Operational Baseline B",
            "record": {
                "timestamp": datetime.utcnow(),
                "transaction_amount": 160.0,
                "transaction_frequency": 3,
                "response_time": 110.0,
                "cpu_utilization": 34.0,
                "memory_utilization": 49.0,
                "error_rate": 0.3,
                "login_count": 4,
                "request_volume": 190,
                "network_volume": 880.0,
                "service": "order-service",
                "status_code": 200
            }
        }
    ]

    generated_alerts = []
    for item in demo_scenarios:
        alert_resp, latency = service.analyze_record(item["record"], persist=True, db=db)
        generated_alerts.append({
            "scenario": item["name"],
            "alert_id": alert_resp.id,
            "severity": alert_resp.severity,
            "anomaly_score": alert_resp.anomaly_score,
            "confidence": alert_resp.confidence,
            "priority_score": alert_resp.priority_score,
            "justification": alert_resp.human_readable_justification
        })

    return {
        "message": f"Successfully generated {len(generated_alerts)} live demonstration records through the pipeline.",
        "alerts": generated_alerts
    }
