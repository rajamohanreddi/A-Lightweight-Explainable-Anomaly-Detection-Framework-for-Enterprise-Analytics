"""
Dashboard and Evaluation Schemas
================================
Pydantic schemas for aggregated metrics, charts, and objective experimental evaluation.
"""

from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field

class SeverityItem(BaseModel):
    name: str
    count: int
    color: str

class TopRuleItem(BaseModel):
    rule_id: str
    name: str
    count: int

class TimelineItem(BaseModel):
    id: str
    time: str
    timestamp: str
    anomaly_score: float
    priority_score: float
    confidence: float
    severity: str
    is_anomaly: bool

class DashboardStatsResponse(BaseModel):
    total_records: int
    total_anomalies: int
    normal_records: int
    critical_count: int
    high_count: int
    medium_count: int
    low_count: int
    new_count: int
    acknowledged_count: int
    resolved_count: int
    avg_anomaly_score: float
    avg_confidence: float
    avg_priority: float
    anomaly_avg_score: float
    anomaly_avg_confidence: float
    severity_distribution: List[SeverityItem]
    top_triggered_rules: List[TopRuleItem]
    timeline: List[TimelineItem]

class DetectorEvaluationMetric(BaseModel):
    detector_name: str
    sample_size: int
    ground_truth_anomalies: int
    detected_anomalies: int
    true_positives: int
    false_positives: int
    true_negatives: int
    false_negatives: int
    precision: float = Field(..., description="Precision = TP / (TP + FP)")
    recall: float = Field(..., description="Recall = TP / (TP + FN)")
    f1_score: float = Field(..., description="F1 Score = 2*(P*R)/(P+R)")
    false_positive_rate: float = Field(..., description="FPR = FP / (FP + TN)")
    accuracy: float = Field(..., description="Accuracy = (TP + TN) / Total")
    avg_inference_latency_ms: float = Field(..., description="Empirical measured latency per record in ms")

class ExplainabilityEvaluationMetric(BaseModel):
    total_evaluated_anomalies: int
    anomalies_with_at_least_one_rule: int
    rule_explanation_coverage_pct: float = Field(..., description="Percentage of detected anomalies explained by rules")
    avg_rules_per_anomaly: float
    avg_confidence_score: float

class EvaluationResponse(BaseModel):
    primary_detector: DetectorEvaluationMetric
    secondary_detector: Optional[DetectorEvaluationMetric] = None
    explainability_metrics: ExplainabilityEvaluationMetric
    dataset_info: Dict[str, Any]
