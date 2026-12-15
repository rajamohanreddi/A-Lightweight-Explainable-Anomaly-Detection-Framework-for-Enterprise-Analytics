"""
Database Repository Module
==========================
Encapsulates all database operations, querying, filtering, and aggregation
for the alert lifecycle and analytics dashboard.
"""

from typing import List, Dict, Any, Optional, Tuple
from datetime import datetime, timedelta
import json
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import func, desc, asc, and_, or_
from backend.app.database.models import AlertModel, EnterpriseRecordModel, TriggeredRuleModel, generate_alert_id

class AlertRepository:
    @staticmethod
    def create_alert_with_record(
        db: Session,
        record_dict: Dict[str, Any],
        is_anomaly: bool,
        anomaly_score: float,
        rule_score: float,
        confidence: float,
        priority_score: float,
        severity: str,
        detector_used: str,
        raw_decision_score: float,
        max_deviation_multiplier: float,
        justification: str,
        rule_details: List[Dict[str, Any]],
        custom_timestamp: Optional[datetime] = None,
        custom_id: Optional[str] = None
    ) -> AlertModel:
        """
        Atomically persists the raw record, calculated scores, alert metadata, and triggered rules.
        """
        ts = custom_timestamp or datetime.utcnow()
        if isinstance(ts, str):
            try:
                ts = datetime.fromisoformat(ts.replace("Z", "+00:00"))
            except Exception:
                ts = datetime.utcnow()

        # 1. Create Enterprise Record
        record = EnterpriseRecordModel(
            timestamp=ts,
            transaction_amount=record_dict.get("transaction_amount"),
            transaction_frequency=record_dict.get("transaction_frequency"),
            response_time=record_dict.get("response_time"),
            cpu_utilization=record_dict.get("cpu_utilization"),
            memory_utilization=record_dict.get("memory_utilization"),
            error_rate=record_dict.get("error_rate"),
            login_count=record_dict.get("login_count"),
            request_volume=record_dict.get("request_volume"),
            network_volume=record_dict.get("network_volume"),
            service=record_dict.get("service", "unknown"),
            status_code=record_dict.get("status_code", 200)
        )
        db.add(record)
        db.flush()  # Populates record.id

        # 2. Create Alert Model
        alert_id = custom_id or generate_alert_id()
        alert = AlertModel(
            id=alert_id,
            record_id=record.id,
            timestamp=ts,
            is_anomaly=is_anomaly,
            anomaly_score=anomaly_score,
            rule_score=rule_score,
            confidence=confidence,
            priority_score=priority_score,
            severity=severity,
            status="NEW",
            detector_used=detector_used,
            raw_decision_score=raw_decision_score,
            max_deviation_multiplier=max_deviation_multiplier,
            human_readable_justification=justification,
            input_snapshot=json.dumps(record_dict, default=str)
        )
        db.add(alert)
        db.flush()

        # 3. Create Triggered Rules
        for rd in rule_details:
            tr = TriggeredRuleModel(
                alert_id=alert.id,
                rule_id=rd["rule_id"],
                rule_name=rd["rule_name"],
                feature_name=rd["feature_name"],
                actual_value=float(rd["actual_value"]),
                threshold_value=float(rd["threshold_value"]),
                deviation_multiplier=float(rd["deviation_multiplier"]),
                severity_weight=float(rd.get("severity_weight", 1.0)),
                description=rd["description"]
            )
            db.add(tr)

        db.commit()
        db.refresh(alert)
        return alert

    @staticmethod
    def get_alerts(
        db: Session,
        skip: int = 0,
        limit: int = 50,
        severity: Optional[str] = None,
        status: Optional[str] = None,
        is_anomaly: Optional[bool] = None,
        service: Optional[str] = None,
        search: Optional[str] = None
    ) -> Tuple[List[AlertModel], int]:
        """
        Retrieves paginated and filtered alerts with total count.
        """
        query = db.query(AlertModel).options(joinedload(AlertModel.triggered_rules))

        if severity and severity.upper() != "ALL":
            query = query.filter(AlertModel.severity == severity.upper())

        if status and status.upper() != "ALL":
            query = query.filter(AlertModel.status == status.upper())

        if is_anomaly is not None:
            query = query.filter(AlertModel.is_anomaly == is_anomaly)

        if search:
            search_pattern = f"%{search}%"
            query = query.filter(
                or_(
                    AlertModel.id.ilike(search_pattern),
                    AlertModel.human_readable_justification.ilike(search_pattern),
                    AlertModel.severity.ilike(search_pattern)
                )
            )

        total = query.count()
        alerts = (
            query.order_by(desc(AlertModel.priority_score), desc(AlertModel.timestamp))
            .offset(skip)
            .limit(limit)
            .all()
        )
        return alerts, total

    @staticmethod
    def get_alert_by_id(db: Session, alert_id: str) -> Optional[AlertModel]:
        """Fetches single alert with loaded relationships."""
        return (
            db.query(AlertModel)
            .options(joinedload(AlertModel.triggered_rules), joinedload(AlertModel.record))
            .filter(AlertModel.id == alert_id)
            .first()
        )

    @staticmethod
    def update_alert_status(
        db: Session,
        alert_id: str,
        new_status: str,
        notes: Optional[str] = None
    ) -> Optional[AlertModel]:
        alert = db.query(AlertModel).filter(AlertModel.id == alert_id).first()
        if not alert:
            return None

        alert.status = new_status.upper()
        if notes:
            alert.notes = notes
        alert.updated_at = datetime.utcnow()
        db.commit()
        db.refresh(alert)
        return alert

    @staticmethod
    def get_dashboard_summary(db: Session) -> Dict[str, Any]:
        """
        Aggregates operational KPIs for the main dashboard cards and charts.
        """
        total_records = db.query(func.count(AlertModel.id)).scalar() or 0
        total_anomalies = db.query(func.count(AlertModel.id)).filter(AlertModel.is_anomaly == True).scalar() or 0
        
        # Severity Counts
        sev_counts = dict(
            db.query(AlertModel.severity, func.count(AlertModel.id))
            .group_by(AlertModel.severity)
            .all()
        )
        
        # Status Counts
        status_counts = dict(
            db.query(AlertModel.status, func.count(AlertModel.id))
            .group_by(AlertModel.status)
            .all()
        )

        # Averages
        avg_score = db.query(func.avg(AlertModel.anomaly_score)).scalar() or 0.0
        avg_confidence = db.query(func.avg(AlertModel.confidence)).scalar() or 0.0
        avg_priority = db.query(func.avg(AlertModel.priority_score)).scalar() or 0.0

        # Anomaly-only averages
        anomaly_avg_score = db.query(func.avg(AlertModel.anomaly_score)).filter(AlertModel.is_anomaly == True).scalar() or 0.0
        anomaly_avg_conf = db.query(func.avg(AlertModel.confidence)).filter(AlertModel.is_anomaly == True).scalar() or 0.0

        # Top Triggered Rules
        top_rules = (
            db.query(
                TriggeredRuleModel.rule_name,
                TriggeredRuleModel.rule_id,
                func.count(TriggeredRuleModel.id).label("count")
            )
            .group_by(TriggeredRuleModel.rule_name, TriggeredRuleModel.rule_id)
            .order_by(desc("count"))
            .limit(6)
            .all()
        )

        # Timeline / Trend over last records
        recent_alerts = (
            db.query(
                AlertModel.id,
                AlertModel.timestamp,
                AlertModel.anomaly_score,
                AlertModel.priority_score,
                AlertModel.confidence,
                AlertModel.severity,
                AlertModel.is_anomaly
            )
            .order_by(desc(AlertModel.timestamp))
            .limit(30)
            .all()
        )

        timeline_data = [
            {
                "id": a.id,
                "time": a.timestamp.strftime("%H:%M:%S") if a.timestamp else "",
                "timestamp": a.timestamp.isoformat() if a.timestamp else "",
                "anomaly_score": round(a.anomaly_score, 1),
                "priority_score": round(a.priority_score, 1),
                "confidence": round(a.confidence, 1),
                "severity": a.severity,
                "is_anomaly": a.is_anomaly
            }
            for a in reversed(recent_alerts)
        ]

        return {
            "total_records": total_records,
            "total_anomalies": total_anomalies,
            "normal_records": total_records - total_anomalies,
            "critical_count": sev_counts.get("CRITICAL", 0),
            "high_count": sev_counts.get("HIGH", 0),
            "medium_count": sev_counts.get("MEDIUM", 0),
            "low_count": sev_counts.get("LOW", 0),
            "new_count": status_counts.get("NEW", 0),
            "acknowledged_count": status_counts.get("ACKNOWLEDGED", 0),
            "resolved_count": status_counts.get("RESOLVED", 0),
            "avg_anomaly_score": round(avg_score, 1),
            "avg_confidence": round(avg_confidence, 1),
            "avg_priority": round(avg_priority, 1),
            "anomaly_avg_score": round(anomaly_avg_score, 1),
            "anomaly_avg_confidence": round(anomaly_avg_conf, 1),
            "severity_distribution": [
                {"name": "LOW", "count": sev_counts.get("LOW", 0), "color": "#10b981"},
                {"name": "MEDIUM", "count": sev_counts.get("MEDIUM", 0), "color": "#f59e0b"},
                {"name": "HIGH", "count": sev_counts.get("HIGH", 0), "color": "#f97316"},
                {"name": "CRITICAL", "count": sev_counts.get("CRITICAL", 0), "color": "#ef4444"}
            ],
            "top_triggered_rules": [
                {"rule_id": r.rule_id, "name": r.rule_name, "count": r.count}
                for r in top_rules
            ],
            "timeline": timeline_data
        }
