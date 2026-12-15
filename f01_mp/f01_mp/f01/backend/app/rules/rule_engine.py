"""
Deterministic Rule-Based Justification Engine
=============================================
Evaluates enterprise records against statistical baseline thresholds to produce
transparent, deterministic, human-readable explanations.

Key Academic Principles:
1. No black-box explanation methods (No LLMs, No SHAP, No LIME).
2. Every explanation is strictly grounded in actual feature values and threshold multipliers.
3. Multiple concurrent rule violations are structured and synthesized coherently.
"""

from typing import Dict, Any, List, Tuple
from pydantic import BaseModel, Field
from backend.app.rules.rule_config import RuleThresholds

class TriggeredRuleDetail(BaseModel):
    rule_id: str = Field(..., description="Unique structured identifier of the rule")
    rule_name: str = Field(..., description="Human-readable rule name")
    feature_name: str = Field(..., description="Enterprise feature evaluated")
    actual_value: float = Field(..., description="Observed feature value")
    threshold_value: float = Field(..., description="Configured normal threshold")
    deviation_multiplier: float = Field(..., description="Magnitude of violation (actual / threshold)")
    severity_weight: float = Field(..., description="Rule severity weight (0.0 to 1.0)")
    description: str = Field(..., description="Individual rule explanation fragment")

class RuleEvaluationResult(BaseModel):
    has_triggered_rules: bool
    triggered_rules: List[str]
    rule_details: List[TriggeredRuleDetail]
    composite_rule_score: float = Field(..., description="Aggregated rule severity score (0 - 100)")
    max_deviation_multiplier: float = Field(..., description="Highest feature deviation factor")
    human_readable_justification: str = Field(..., description="Synthesized plain-text explanation")

class RuleEngine:
    def __init__(self, thresholds: RuleThresholds = None):
        self.thresholds = thresholds or RuleThresholds()

    def update_thresholds(self, thresholds: RuleThresholds) -> None:
        self.thresholds = thresholds

    def evaluate_record(self, record: Dict[str, Any]) -> RuleEvaluationResult:
        """
        Evaluates a single enterprise record dictionary against deterministic rules.
        """
        t = self.thresholds
        details: List[TriggeredRuleDetail] = []

        # Helper for rule evaluation
        def check_numeric_rule(
            rule_id: str,
            rule_name: str,
            feature_name: str,
            actual: Any,
            threshold: float,
            unit: str,
            weight: float,
            template: str
        ):
            if actual is None:
                return
            try:
                val = float(actual)
            except (ValueError, TypeError):
                return

            if val > threshold and threshold > 0:
                multiplier = round(val / threshold, 2)
                desc = template.format(
                    val=val,
                    threshold=threshold,
                    unit=unit,
                    multiplier=multiplier
                )
                details.append(TriggeredRuleDetail(
                    rule_id=rule_id,
                    rule_name=rule_name,
                    feature_name=feature_name,
                    actual_value=round(val, 2),
                    threshold_value=round(threshold, 2),
                    deviation_multiplier=multiplier,
                    severity_weight=weight,
                    description=desc
                ))

        # 1. Transaction Amount
        check_numeric_rule(
            rule_id="HIGH_TRANSACTION_AMOUNT",
            rule_name="High Transaction Amount",
            feature_name="transaction_amount",
            actual=record.get("transaction_amount"),
            threshold=t.transaction_amount_max,
            unit="$",
            weight=0.90,
            template="transaction amount (${val:,.2f}) is approximately {multiplier}x above normal threshold (${threshold:,.2f})"
        )

        # 2. Transaction Frequency
        check_numeric_rule(
            rule_id="HIGH_TRANSACTION_FREQUENCY",
            rule_name="Elevated Transaction Velocity",
            feature_name="transaction_frequency",
            actual=record.get("transaction_frequency"),
            threshold=t.transaction_frequency_max,
            unit="txn/min",
            weight=0.75,
            template="transaction frequency ({val:.0f} txn/min) exceeds normal threshold ({threshold:.0f} txn/min) by {multiplier}x"
        )

        # 3. CPU Utilization
        check_numeric_rule(
            rule_id="HIGH_CPU_UTILIZATION",
            rule_name="Critical CPU Saturation",
            feature_name="cpu_utilization",
            actual=record.get("cpu_utilization"),
            threshold=t.cpu_utilization_max,
            unit="%",
            weight=0.85,
            template="CPU utilization ({val:.1f}%) is {multiplier}x above baseline limit ({threshold:.1f}%)"
        )

        # 4. Memory Utilization
        check_numeric_rule(
            rule_id="HIGH_MEMORY_UTILIZATION",
            rule_name="Critical Memory Pressure",
            feature_name="memory_utilization",
            actual=record.get("memory_utilization"),
            threshold=t.memory_utilization_max,
            unit="%",
            weight=0.80,
            template="memory utilization ({val:.1f}%) exceeds normal threshold ({threshold:.1f}%)"
        )

        # 5. Error Rate
        check_numeric_rule(
            rule_id="HIGH_ERROR_RATE",
            rule_name="Severe Error Rate Spike",
            feature_name="error_rate",
            actual=record.get("error_rate"),
            threshold=t.error_rate_max,
            unit="%",
            weight=0.95,
            template="error rate ({val:.2f}%) exceeds acceptable operational threshold ({threshold:.2f}%) by {multiplier}x"
        )

        # 6. Response Time / Latency
        check_numeric_rule(
            rule_id="HIGH_RESPONSE_TIME",
            rule_name="Extreme Application Latency",
            feature_name="response_time",
            actual=record.get("response_time"),
            threshold=t.response_time_max,
            unit="ms",
            weight=0.85,
            template="response time ({val:.1f} ms) is {multiplier}x higher than normal baseline ({threshold:.1f} ms)"
        )

        # 7. Login Count
        check_numeric_rule(
            rule_id="HIGH_LOGIN_ACTIVITY",
            rule_name="Abnormal Login Velocity",
            feature_name="login_count",
            actual=record.get("login_count"),
            threshold=t.login_count_max,
            unit="logins/min",
            weight=0.75,
            template="login count ({val:.0f} logins/min) is {multiplier}x above expected limit ({threshold:.0f} logins/min)"
        )

        # 8. Request Volume
        check_numeric_rule(
            rule_id="HIGH_REQUEST_VOLUME",
            rule_name="Surge in Request Volume",
            feature_name="request_volume",
            actual=record.get("request_volume"),
            threshold=t.request_volume_max,
            unit="req/min",
            weight=0.70,
            template="request volume ({val:,.0f} req/min) exceeds normal capacity ({threshold:,.0f} req/min) by {multiplier}x"
        )

        # 9. Network Volume
        check_numeric_rule(
            rule_id="HIGH_NETWORK_VOLUME",
            rule_name="Abnormal Network Throughput",
            feature_name="network_volume",
            actual=record.get("network_volume"),
            threshold=t.network_volume_max,
            unit="KB/s",
            weight=0.65,
            template="network throughput ({val:,.1f} KB/s) is {multiplier}x above normal ({threshold:,.1f} KB/s)"
        )

        # 10. Status Code Rule
        status_code = record.get("status_code")
        if status_code is not None:
            try:
                sc = int(status_code)
                if sc in (500, 502, 503, 504):
                    details.append(TriggeredRuleDetail(
                        rule_id="SERVER_FAULT_STATUS",
                        rule_name="HTTP 5xx Server Outage Status",
                        feature_name="status_code",
                        actual_value=float(sc),
                        threshold_value=499.0,
                        deviation_multiplier=1.0,
                        severity_weight=0.80,
                        description=f"HTTP status code {sc} indicates backend service failure or timeout"
                    ))
            except (ValueError, TypeError):
                pass

        # 11. Multi-Layer Compound Rule
        if len(details) >= 3:
            details.append(TriggeredRuleDetail(
                rule_id="MULTI_LAYER_SYSTEM_STRESS",
                rule_name="Multi-Subsystem Compound Anomaly",
                feature_name="composite",
                actual_value=float(len(details)),
                threshold_value=3.0,
                deviation_multiplier=round(len(details) / 3.0, 2),
                severity_weight=1.00,
                description=f"Concurrent breach of {len(details)} independent operational rules across infrastructure and application layers"
            ))

        # Synthesize Results
        triggered_rule_ids = [d.rule_id for d in details]
        has_triggered = len(details) > 0
        
        max_dev = max([d.deviation_multiplier for d in details], default=1.0)
        
        # Compute composite rule score (0 - 100)
        if has_triggered:
            # Base score from weights + scaling by deviation
            weights_sum = sum(d.severity_weight for d in details)
            # Normalize: each rule adds weight, capped at 100.0
            base_rule_score = min(100.0, (weights_sum / 2.5) * 60.0 + min(40.0, (max_dev - 1.0) * 15.0))
            composite_rule_score = round(max(25.0, min(100.0, base_rule_score)), 2)
        else:
            composite_rule_score = 0.0

        # Construct Natural Language Justification
        if has_triggered:
            fragments = [d.description for d in details if d.rule_id != "MULTI_LAYER_SYSTEM_STRESS"]
            if len(fragments) == 1:
                justification = f"Anomaly alert triggered because {fragments[0]}."
            elif len(fragments) == 2:
                justification = f"Anomaly alert triggered because {fragments[0]}, and {fragments[1]}."
            else:
                last_fragment = fragments[-1]
                earlier = ", ".join(fragments[:-1])
                justification = f"Anomaly alert triggered because {earlier}, and {last_fragment}."
            
            if "MULTI_LAYER_SYSTEM_STRESS" in triggered_rule_ids:
                justification += " Multiple operational subsystems are concurrently impacted."
        else:
            justification = "Operational telemetry is within established statistical baseline ranges; no deterministic domain rules violated."

        return RuleEvaluationResult(
            has_triggered_rules=has_triggered,
            triggered_rules=triggered_rule_ids,
            rule_details=details,
            composite_rule_score=composite_rule_score,
            max_deviation_multiplier=max_dev,
            human_readable_justification=justification
        )
