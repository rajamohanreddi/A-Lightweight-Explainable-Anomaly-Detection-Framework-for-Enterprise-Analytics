"""
Severity Scoring Module
=======================
Deterministically maps numerical composite alert scores to standardized enterprise
incident severity tiers: LOW, MEDIUM, HIGH, CRITICAL.
"""

from enum import Enum
from typing import Dict, Any
from backend.app.config import settings

class AlertSeverity(str, Enum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"

SEVERITY_METADATA: Dict[AlertSeverity, Dict[str, Any]] = {
    AlertSeverity.LOW: {
        "label": "Low",
        "color": "#10b981",  # Green/Emerald
        "bg_color": "rgba(16, 185, 129, 0.15)",
        "description": "Routine operational variation; no immediate analyst action required.",
        "sla_hours": 24
    },
    AlertSeverity.MEDIUM: {
        "label": "Medium",
        "color": "#f59e0b",  # Amber/Yellow
        "bg_color": "rgba(245, 158, 11, 0.15)",
        "description": "Moderate operational deviation; review during standard monitoring queue.",
        "sla_hours": 8
    },
    AlertSeverity.HIGH: {
        "label": "High",
        "color": "#f97316",  # Orange
        "bg_color": "rgba(249, 115, 22, 0.15)",
        "description": "Significant abnormal behavior detected; prompt analyst investigation recommended.",
        "sla_hours": 2
    },
    AlertSeverity.CRITICAL: {
        "label": "Critical",
        "color": "#ef4444",  # Crimson Red
        "bg_color": "rgba(239, 68, 68, 0.15)",
        "description": "Severe multi-factor anomaly with high breach potential; immediate intervention required.",
        "sla_hours": 0.5
    }
}

def calculate_severity(score: float) -> AlertSeverity:
    """
    Deterministically maps 0-100 score to AlertSeverity tier.
    """
    if score <= settings.SEVERITY_LOW_MAX:
        return AlertSeverity.LOW
    elif score <= settings.SEVERITY_MEDIUM_MAX:
        return AlertSeverity.MEDIUM
    elif score <= settings.SEVERITY_HIGH_MAX:
        return AlertSeverity.HIGH
    else:
        return AlertSeverity.CRITICAL
