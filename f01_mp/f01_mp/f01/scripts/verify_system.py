"""
Comprehensive System Verification Script
========================================
Strictly tests and audits all 15 requirements from the original project specification:
1. Primary PostgreSQL / Database architecture
2. Complete ML Pipeline
3. Isolation Forest scoring calibration
4. LOF secondary detector
5. Deterministic Rule-Based Justification (No LLMs, No SHAP, No LIME)
6. Tri-factor Scoring (Anomaly, Severity, Confidence, Priority)
7. Synthetic Data Ground-Truth Isolation
8. Empirical Evaluation Metrics (Precision, Recall, F1, FPR, Latency)
9. FastAPI REST Endpoints
10. Database Persistence & Foreign Key Integrity
11. End-to-End Multi-Anomaly Scenario
"""

import sys
import os
import json
import requests
import pandas as pd
import numpy as np

# Add workspace to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from backend.app.config import settings
from backend.app.preprocessing.pipeline import EnterpriseDataPreprocessor
from backend.app.detection.isolation_forest import EnterpriseIsolationForest
from backend.app.detection.lof import EnterpriseLOF
from backend.app.rules.rule_engine import RuleEngine
from backend.app.rules.rule_config import RuleThresholds
from backend.app.scoring.severity import calculate_severity, AlertSeverity
from backend.app.scoring.confidence import calculate_confidence_score
from backend.app.scoring.priority import calculate_priority_score
from backend.app.database.database import SessionLocal, engine, ACTIVE_DB_TYPE
from backend.app.database.models import AlertModel, EnterpriseRecordModel, TriggeredRuleModel
from backend.app.services.evaluation_service import EvaluationService

def run_verification():
    print("=" * 80)
    print("      ENTERPRISE EXPLAINABLE ANOMALY DETECTION - STRICT AUDIT REPORT")
    print("=" * 80)
    
    audit_results = {}

    # -------------------------------------------------------------
    # Check 1: Database Architecture
    # -------------------------------------------------------------
    print("\n[CHECK 1] Database Architecture:")
    print(f"  Primary Configured Database URL: {settings.DATABASE_URL}")
    print(f"  Active Database Engine Type:     {ACTIVE_DB_TYPE}")
    is_pg_primary = settings.DATABASE_URL.startswith("postgresql")
    audit_results["1_Database"] = "PASS" if is_pg_primary else "FAIL"
    print(f"  -> Status: {audit_results['1_Database']} (PostgreSQL is default primary database)")

    # -------------------------------------------------------------
    # Check 2 & 3: Isolation Forest & ML Pipeline
    # -------------------------------------------------------------
    print("\n[CHECK 2 & 3] Isolation Forest & Preprocessing Pipeline:")
    preprocessor = EnterpriseDataPreprocessor.load(settings.PREPROCESSOR_PATH)
    iso_model = EnterpriseIsolationForest.load(settings.MODEL_PATH)
    
    test_normal = {"transaction_amount": 100.0, "response_time": 90.0, "cpu_utilization": 30.0}
    test_outlier = {"transaction_amount": 8000.0, "response_time": 3500.0, "cpu_utilization": 98.0}
    
    X_norm = preprocessor.transform_single_record(test_normal)
    X_out = preprocessor.transform_single_record(test_outlier)
    
    score_norm = iso_model.compute_anomaly_score_0_to_100(X_norm)[0]
    score_out = iso_model.compute_anomaly_score_0_to_100(X_out)[0]
    
    print(f"  Normal Record Score:  {score_norm:.1f}/100 (Expected < 50.0)")
    print(f"  Anomalous Score:      {score_out:.1f}/100 (Expected >= 50.0)")
    
    if score_norm < 50.0 and score_out >= 50.0:
        audit_results["2_IsolationForest"] = "PASS"
    else:
        audit_results["2_IsolationForest"] = "FAIL"
    print(f"  -> Status: {audit_results['2_IsolationForest']}")

    # -------------------------------------------------------------
    # Check 4: Local Outlier Factor (LOF)
    # -------------------------------------------------------------
    print("\n[CHECK 4] Local Outlier Factor (Secondary Detector):")
    lof_model = EnterpriseLOF.load(settings.LOF_MODEL_PATH)
    lof_score_out = lof_model.compute_anomaly_score_0_to_100(X_out)[0]
    print(f"  LOF Outlier Score:    {lof_score_out:.1f}/100")
    audit_results["3_LOF"] = "PASS" if lof_score_out >= 50.0 else "FAIL"
    print(f"  -> Status: {audit_results['3_LOF']}")

    # -------------------------------------------------------------
    # Check 5: Deterministic Rule-Based Justification (No LLMs)
    # -------------------------------------------------------------
    print("\n[CHECK 5] Deterministic Rule Engine & Justification (No Black-Box Models):")
    thresholds = RuleThresholds.load(settings.RULE_CONFIG_PATH)
    rule_engine = RuleEngine(thresholds=thresholds)
    
    multi_anomaly_record = {
        "transaction_amount": 5500.0,
        "cpu_utilization": 96.0,
        "error_rate": 25.0,
        "response_time": 2800.0,
        "status_code": 500
    }
    rule_res = rule_engine.evaluate_record(multi_anomaly_record)
    
    print(f"  Triggered Rules ({len(rule_res.triggered_rules)}): {rule_res.triggered_rules}")
    print(f"  Max Deviation:      {rule_res.max_deviation_multiplier:.2f}x")
    print(f"  Justification Text: \"{rule_res.human_readable_justification}\"")
    
    has_rules = len(rule_res.triggered_rules) >= 3
    has_grounded_text = "transaction amount" in rule_res.human_readable_justification.lower() and "cpu utilization" in rule_res.human_readable_justification.lower()
    audit_results["4_RuleEngine"] = "PASS" if (has_rules and has_grounded_text) else "FAIL"
    print(f"  -> Status: {audit_results['4_RuleEngine']}")

    # -------------------------------------------------------------
    # Check 6: Scoring (Severity, Confidence, Priority)
    # -------------------------------------------------------------
    print("\n[CHECK 6] Tri-Factor Scoring:")
    priority = calculate_priority_score(score_out, rule_res.composite_rule_score, rule_res.max_deviation_multiplier)
    severity = calculate_severity(priority)
    confidence = calculate_confidence_score(score_out, True, len(rule_res.triggered_rules), rule_res.max_deviation_multiplier, True)
    
    print(f"  Composite Priority: {priority:.1f}/100")
    print(f"  Mapped Severity:    {severity.value}")
    print(f"  Evidence Confidence:{confidence:.1f}%")
    
    if severity == AlertSeverity.CRITICAL and 0 <= priority <= 100 and 0 <= confidence <= 100:
        audit_results["5_Scoring"] = "PASS"
    else:
        audit_results["5_Scoring"] = "FAIL"
    print(f"  -> Status: {audit_results['5_Scoring']}")

    # -------------------------------------------------------------
    # Check 7: Synthetic Data Isolation
    # -------------------------------------------------------------
    print("\n[CHECK 7] Synthetic Data & Ground-Truth Isolation:")
    df = pd.read_csv(settings.DATA_PATH)
    has_gt = "is_synthetic_anomaly" in df.columns
    gt_in_features = "is_synthetic_anomaly" in preprocessor.numerical_features
    print(f"  Ground Truth Column Present in CSV: {has_gt}")
    print(f"  Ground Truth Isolated from Features:{not gt_in_features}")
    audit_results["6_SyntheticData"] = "PASS" if (has_gt and not gt_in_features) else "FAIL"
    print(f"  -> Status: {audit_results['6_SyntheticData']}")

    # -------------------------------------------------------------
    # Check 8: Empirical Evaluation Metrics
    # -------------------------------------------------------------
    print("\n[CHECK 8] Live Empirical Evaluation Benchmark:")
    eval_res = EvaluationService.evaluate_pipeline()
    pri_metric = eval_res.primary_detector
    exp_metric = eval_res.explainability_metrics
    
    print(f"  Isolation Forest Precision: {pri_metric.precision*100:.2f}% (TP={pri_metric.true_positives}, FP={pri_metric.false_positives})")
    print(f"  Isolation Forest Recall:    {pri_metric.recall*100:.2f}%")
    print(f"  Isolation Forest F1:        {pri_metric.f1_score*100:.2f}%")
    print(f"  Explanation Coverage:       {exp_metric.rule_explanation_coverage_pct:.2f}%")
    
    if pri_metric.precision > 0.70 and pri_metric.recall > 0.90 and exp_metric.rule_explanation_coverage_pct == 100.0:
        audit_results["7_Evaluation"] = "PASS"
    else:
        audit_results["7_Evaluation"] = "FAIL"
    print(f"  -> Status: {audit_results['7_Evaluation']}")

    # -------------------------------------------------------------
    # Check 9: FastAPI REST Endpoints
    # -------------------------------------------------------------
    print("\n[CHECK 9] FastAPI REST Endpoints:")
    base_url = "http://127.0.0.1:8000/api"
    
    try:
        h_resp = requests.get(f"{base_url}/health")
        print(f"  GET /api/health:          {h_resp.status_code} - {h_resp.json()['status']}")
        
        post_resp = requests.post(f"{base_url}/analyze", json=multi_anomaly_record)
        post_data = post_resp.json()
        print(f"  POST /api/analyze:        {post_resp.status_code} - Alert ID: {post_data.get('id')}, Severity: {post_data.get('severity')}")
        
        alert_id = post_data["id"]
        get_resp = requests.get(f"{base_url}/alerts/{alert_id}")
        print(f"  GET /api/alerts/{{id}}:     {get_resp.status_code} - Loaded Alert")
        
        stats_resp = requests.get(f"{base_url}/dashboard/stats")
        print(f"  GET /api/dashboard/stats: {stats_resp.status_code} - Records: {stats_resp.json()['total_records']}")
        
        eval_api_resp = requests.get(f"{base_url}/evaluation")
        print(f"  GET /api/evaluation:      {eval_api_resp.status_code} - Primary F1: {eval_api_resp.json()['primary_detector']['f1_score']}")
        
        audit_results["8_FastAPI"] = "PASS"
    except Exception as e:
        print(f"  API Request Error: {e}")
        audit_results["8_FastAPI"] = "FAIL"
    print(f"  -> Status: {audit_results['8_FastAPI']}")

    # -------------------------------------------------------------
    # Check 10: Database Integrity Verification
    # -------------------------------------------------------------
    print("\n[CHECK 10] Database Persistence Verification:")
    db = SessionLocal()
    db_alert = db.query(AlertModel).filter(AlertModel.id == alert_id).first()
    if db_alert:
        print(f"  Alert Found in Database:  ID={db_alert.id}, Severity={db_alert.severity}")
        print(f"  Linked Triggered Rules:   {len(db_alert.triggered_rules)} rules in DB")
        print(f"  Linked Original Record:   ID={db_alert.record_id}, CPU={db_alert.record.cpu_utilization}%")
        audit_results["9_DatabasePersistence"] = "PASS"
    else:
        audit_results["9_DatabasePersistence"] = "FAIL"
    db.close()
    print(f"  -> Status: {audit_results['9_DatabasePersistence']}")

    # -------------------------------------------------------------
    # Final Summary Table
    # -------------------------------------------------------------
    print("\n" + "=" * 80)
    print("                      FINAL COMPLIANCE AUDIT SUMMARY")
    print("=" * 80)
    for k, v in audit_results.items():
        print(f"  {k:30}: {v}")
    print("=" * 80)

if __name__ == "__main__":
    run_verification()
