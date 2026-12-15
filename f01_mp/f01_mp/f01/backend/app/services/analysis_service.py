"""
Core Analysis Service Module
============================
Orchestrates the complete end-to-end anomaly detection, deterministic rule evaluation,
multi-factor scoring, and persistence pipeline.
"""

import time
import json
from typing import Dict, Any, Optional, List, Tuple
from sqlalchemy.orm import Session
import numpy as np
import pandas as pd

from backend.app.config import settings
from backend.app.preprocessing.pipeline import EnterpriseDataPreprocessor
from backend.app.detection.base import BaseAnomalyDetector
from backend.app.detection.isolation_forest import EnterpriseIsolationForest
from backend.app.detection.lof import EnterpriseLOF
from backend.app.detection.detector_factory import DetectorFactory
from backend.app.rules.rule_engine import RuleEngine, RuleEvaluationResult
from backend.app.rules.rule_config import RuleThresholds
from backend.app.scoring.severity import calculate_severity, AlertSeverity
from backend.app.scoring.confidence import calculate_confidence_score
from backend.app.scoring.priority import calculate_priority_score
from backend.app.database.repositories import AlertRepository
from backend.app.database.models import AlertModel
from backend.app.schemas.alert import AlertResponse, TriggeredRuleSchema

class AnalysisService:
    _instance = None

    def __init__(self):
        self.preprocessor: Optional[EnterpriseDataPreprocessor] = None
        self.primary_detector: Optional[BaseAnomalyDetector] = None
        self.secondary_detector: Optional[BaseAnomalyDetector] = None
        self.rule_engine: Optional[RuleEngine] = None
        self.is_ready = False

    @classmethod
    def get_instance(cls) -> "AnalysisService":
        if cls._instance is None:
            cls._instance = cls()
            cls._instance.initialize_pipeline()
        return cls._instance

    def initialize_pipeline(self) -> bool:
        """Loads artifacts from disk or initializes fallback default models."""
        try:
            # 1. Load or initialize Preprocessor
            try:
                self.preprocessor = EnterpriseDataPreprocessor.load(settings.PREPROCESSOR_PATH)
            except Exception:
                self.preprocessor = EnterpriseDataPreprocessor()

            # 2. Load or initialize Rule Engine with baseline thresholds
            try:
                thresholds = RuleThresholds.load(settings.RULE_CONFIG_PATH)
                self.rule_engine = RuleEngine(thresholds=thresholds)
            except Exception:
                self.rule_engine = RuleEngine(thresholds=RuleThresholds())

            # 3. Load or create Primary Detector (Isolation Forest)
            try:
                self.primary_detector = DetectorFactory.load_detector(
                    filepath=settings.MODEL_PATH,
                    detector_type="isolation_forest"
                )
            except Exception:
                self.primary_detector = EnterpriseIsolationForest(
                    n_estimators=settings.N_ESTIMATORS,
                    contamination=settings.CONTAMINATION,
                    random_state=settings.RANDOM_STATE
                )

            # 4. Optional Secondary Detector (LOF)
            try:
                self.secondary_detector = DetectorFactory.load_detector(
                    filepath=settings.LOF_MODEL_PATH,
                    detector_type="lof"
                )
            except Exception:
                self.secondary_detector = None

            self.is_ready = True
            return True
        except Exception as e:
            print(f"[WARN] Pipeline initialization warning: {e}")
            return False

    def analyze_record(
        self,
        record_dict: Dict[str, Any],
        persist: bool = True,
        db: Optional[Session] = None
    ) -> Tuple[AlertResponse, float]:
        """
        Executes the complete pipeline for a single enterprise record.

        Returns:
        --------
        (AlertResponse, latency_ms)
        """
        start_time = time.perf_counter()

        # Step 1: Preprocessing
        if not self.preprocessor.is_fitted:
            # If not yet fitted, fit on default values so transform succeeds
            dummy_df = pd.DataFrame([record_dict])
            self.preprocessor.fit(dummy_df)

        X_scaled = self.preprocessor.transform_single_record(record_dict)

        # Step 2: Anomaly Detection
        if self.primary_detector and self.primary_detector.is_fitted:
            raw_decision = float(self.primary_detector.decision_function(X_scaled)[0])
            anomaly_score = float(self.primary_detector.compute_anomaly_score_0_to_100(X_scaled)[0])
            is_anomaly = bool(self.primary_detector.is_anomaly(X_scaled)[0])
            detector_name = self.primary_detector.name
        else:
            # Fallback heuristic if model not yet fitted on dataset
            raw_decision = 0.0
            anomaly_score = 30.0
            is_anomaly = False
            detector_name = "isolation_forest (unfitted_baseline)"

        # Check secondary detector agreement if present
        detector_agreement = None
        if self.secondary_detector and self.secondary_detector.is_fitted:
            try:
                lof_is_anomaly = bool(self.secondary_detector.is_anomaly(X_scaled)[0])
                detector_agreement = (is_anomaly == lof_is_anomaly)
            except Exception:
                detector_agreement = None

        # Step 3: Deterministic Rule-Based Justification
        rule_result: RuleEvaluationResult = self.rule_engine.evaluate_record(record_dict)

        # Reconcile anomaly flag: If severe rules triggered or ML detector flagged anomaly
        final_is_anomaly = is_anomaly or (rule_result.has_triggered_rules and rule_result.composite_rule_score >= 50.0)

        # Step 4: Scoring & Prioritization
        priority_score = calculate_priority_score(
            detector_anomaly_score=anomaly_score,
            rule_composite_score=rule_result.composite_rule_score,
            max_deviation_multiplier=rule_result.max_deviation_multiplier
        )

        severity = calculate_severity(priority_score)

        confidence = calculate_confidence_score(
            detector_anomaly_score=anomaly_score,
            is_detector_anomaly=final_is_anomaly,
            num_triggered_rules=len(rule_result.triggered_rules),
            max_deviation_multiplier=rule_result.max_deviation_multiplier,
            detector_agreement=detector_agreement
        )

        elapsed_ms = round((time.perf_counter() - start_time) * 1000.0, 3)

        # Step 5: Database Persistence
        rule_details_dicts = [rd.model_dump() for rd in rule_result.rule_details]
        
        if persist and db is not None:
            alert_model = AlertRepository.create_alert_with_record(
                db=db,
                record_dict=record_dict,
                is_anomaly=final_is_anomaly,
                anomaly_score=anomaly_score,
                rule_score=rule_result.composite_rule_score,
                confidence=confidence,
                priority_score=priority_score,
                severity=severity.value,
                detector_used=detector_name,
                raw_decision_score=raw_decision,
                max_deviation_multiplier=rule_result.max_deviation_multiplier,
                justification=rule_result.human_readable_justification,
                rule_details=rule_details_dicts,
                custom_timestamp=record_dict.get("timestamp")
            )
            alert_id = alert_model.id
            created_at = alert_model.created_at
            updated_at = alert_model.updated_at
            status = alert_model.status
        else:
            from datetime import datetime
            import uuid
            alert_id = f"ALT-PREVIEW-{uuid.uuid4().hex[:6].upper()}"
            created_at = datetime.utcnow()
            updated_at = None
            status = "NEW"

        # Build Response
        response = AlertResponse(
            id=alert_id,
            timestamp=record_dict.get("timestamp") or created_at,
            is_anomaly=final_is_anomaly,
            anomaly_score=anomaly_score,
            rule_score=rule_result.composite_rule_score,
            confidence=confidence,
            priority_score=priority_score,
            severity=severity.value,
            status=status,
            detector_used=detector_name,
            max_deviation_multiplier=rule_result.max_deviation_multiplier,
            human_readable_justification=rule_result.human_readable_justification,
            triggered_rules=[TriggeredRuleSchema(**rd) for rd in rule_details_dicts],
            input_data=record_dict,
            created_at=created_at,
            updated_at=updated_at
        )

        return response, elapsed_ms

    def analyze_batch(
        self,
        df: pd.DataFrame,
        persist: bool = True,
        db: Optional[Session] = None,
        max_rows: int = 5000
    ) -> Dict[str, Any]:
        """
        High-performance vectorized batch analysis for uploaded enterprise telemetry datasets.
        Processes up to max_rows using vectorized preprocessing and model evaluation,
        then commits database models in chunks of 500 records.
        """
        import json
        from datetime import datetime
        from backend.app.database.models import EnterpriseRecordModel, AlertModel, TriggeredRuleModel, generate_alert_id

        start_time = time.perf_counter()

        total_input_rows = len(df)
        df_proc = df.head(max_rows).copy()
        num_rows = len(df_proc)

        # 1. Vectorized Preprocessing
        if not self.preprocessor.is_fitted:
            self.preprocessor.fit(df_proc)

        X_scaled = self.preprocessor.transform(df_proc)

        # 2. Vectorized Detector Scoring
        if self.primary_detector and self.primary_detector.is_fitted:
            raw_decisions = self.primary_detector.decision_function(X_scaled)
            anomaly_scores = self.primary_detector.compute_anomaly_score_0_to_100(X_scaled)
            is_anomalies = self.primary_detector.is_anomaly(X_scaled)
            detector_name = self.primary_detector.name
        else:
            raw_decisions = [0.0] * num_rows
            anomaly_scores = [30.0] * num_rows
            is_anomalies = [False] * num_rows
            detector_name = "isolation_forest (baseline)"

        # Check secondary detector agreement
        secondary_anomalies = None
        if self.secondary_detector and self.secondary_detector.is_fitted:
            try:
                secondary_anomalies = self.secondary_detector.is_anomaly(X_scaled)
            except Exception:
                secondary_anomalies = None

        # 3. Rule Evaluation & Score Synthesis
        now = datetime.utcnow()
        anomalies_found = 0
        records_to_insert = []
        alerts_metadata = []

        for idx, (_, row) in enumerate(df_proc.iterrows()):
            row_dict = {
                k: (None if pd.isna(v) else v)
                for k, v in row.to_dict().items()
            }
            ts = row_dict.get("timestamp")
            if isinstance(ts, str):
                try:
                    ts_val = datetime.fromisoformat(ts.replace("Z", "+00:00"))
                except Exception:
                    ts_val = now
            else:
                ts_val = now

            rule_res: RuleEvaluationResult = self.rule_engine.evaluate_record(row_dict)
            
            det_is_anomaly = bool(is_anomalies[idx])
            final_is_anomaly = det_is_anomaly or (rule_res.has_triggered_rules and rule_res.composite_rule_score >= 50.0)
            if final_is_anomaly:
                anomalies_found += 1

            det_agreement = None
            if secondary_anomalies is not None:
                det_agreement = (det_is_anomaly == bool(secondary_anomalies[idx]))

            anom_score = float(anomaly_scores[idx])
            priority = calculate_priority_score(
                detector_anomaly_score=anom_score,
                rule_composite_score=rule_res.composite_rule_score,
                max_deviation_multiplier=rule_res.max_deviation_multiplier
            )
            severity = calculate_severity(priority)
            confidence = calculate_confidence_score(
                detector_anomaly_score=anom_score,
                is_detector_anomaly=final_is_anomaly,
                num_triggered_rules=len(rule_res.triggered_rules),
                max_deviation_multiplier=rule_res.max_deviation_multiplier,
                detector_agreement=det_agreement
            )

            rec_model = EnterpriseRecordModel(
                timestamp=ts_val,
                transaction_amount=row_dict.get("transaction_amount"),
                transaction_frequency=row_dict.get("transaction_frequency"),
                response_time=row_dict.get("response_time"),
                cpu_utilization=row_dict.get("cpu_utilization"),
                memory_utilization=row_dict.get("memory_utilization"),
                error_rate=row_dict.get("error_rate"),
                login_count=row_dict.get("login_count"),
                request_volume=row_dict.get("request_volume"),
                network_volume=row_dict.get("network_volume"),
                service=str(row_dict.get("service", "unknown")),
                status_code=int(row_dict.get("status_code", 200))
            )
            records_to_insert.append(rec_model)

            alerts_metadata.append({
                "ts": ts_val,
                "is_anomaly": final_is_anomaly,
                "anomaly_score": anom_score,
                "rule_score": rule_res.composite_rule_score,
                "confidence": confidence,
                "priority": priority,
                "severity": severity.value,
                "detector_used": detector_name,
                "raw_decision": float(raw_decisions[idx]),
                "max_deviation": rule_res.max_deviation_multiplier,
                "justification": rule_res.human_readable_justification,
                "input_snapshot": json.dumps(row_dict, default=str),
                "rule_details": [rd.model_dump() for rd in rule_res.rule_details]
            })

        # 4. Batch Persistence in Chunks of 500
        if persist and db is not None and records_to_insert:
            CHUNK_SIZE = 500
            for chunk_start in range(0, len(records_to_insert), CHUNK_SIZE):
                chunk_records = records_to_insert[chunk_start:chunk_start + CHUNK_SIZE]
                db.add_all(chunk_records)
                db.flush()  # Assigns record IDs

                chunk_alerts = []
                chunk_rules = []
                for idx_in_chunk, rec in enumerate(chunk_records):
                    global_idx = chunk_start + idx_in_chunk
                    meta = alerts_metadata[global_idx]
                    alert_id = generate_alert_id()

                    alert_obj = AlertModel(
                        id=alert_id,
                        record_id=rec.id,
                        timestamp=meta["ts"],
                        is_anomaly=meta["is_anomaly"],
                        anomaly_score=meta["anomaly_score"],
                        rule_score=meta["rule_score"],
                        confidence=meta["confidence"],
                        priority_score=meta["priority"],
                        severity=meta["severity"],
                        status="NEW",
                        detector_used=meta["detector_used"],
                        raw_decision_score=meta["raw_decision"],
                        max_deviation_multiplier=meta["max_deviation"],
                        human_readable_justification=meta["justification"],
                        input_snapshot=meta["input_snapshot"]
                    )
                    chunk_alerts.append(alert_obj)

                    for rd in meta["rule_details"]:
                        tr = TriggeredRuleModel(
                            alert_id=alert_id,
                            rule_id=rd["rule_id"],
                            rule_name=rd["rule_name"],
                            feature_name=rd["feature_name"],
                            actual_value=float(rd["actual_value"]),
                            threshold_value=float(rd["threshold_value"]),
                            deviation_multiplier=float(rd["deviation_multiplier"]),
                            severity_weight=float(rd.get("severity_weight", 1.0)),
                            description=rd["description"]
                        )
                        chunk_rules.append(tr)

                db.add_all(chunk_alerts)
                if chunk_rules:
                    db.add_all(chunk_rules)
                db.commit()

        elapsed_ms = round((time.perf_counter() - start_time) * 1000.0, 2)
        anomaly_rate = round((anomalies_found / num_rows * 100), 2) if num_rows > 0 else 0.0

        return {
            "rows_processed": num_rows,
            "total_file_rows": total_input_rows,
            "anomalies_found": anomalies_found,
            "anomaly_rate_pct": anomaly_rate,
            "elapsed_ms": elapsed_ms
        }
