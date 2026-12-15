"""
Standalone Evaluation Runner Script
===================================
Runs comprehensive academic evaluation of the unsupervised anomaly detectors
and deterministic rule-based explainability engine against the benchmark dataset.
"""

import os
import sys

# Add workspace root to sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from backend.app.services.evaluation_service import EvaluationService
from scripts.train_model import train_and_export_artifacts
from backend.app.config import settings

def main():
    if not os.path.exists(settings.MODEL_PATH) or not os.path.exists(settings.EVALUATION_DATA_PATH):
        print("Required artifacts or evaluation dataset missing. Running training pipeline first...")
        train_and_export_artifacts()

    print("\n" + "="*70)
    print("      ACADEMIC EVALUATION & OBJECTIVE BENCHMARKING REPORT")
    print("="*70)

    results = EvaluationService.evaluate_pipeline()
    
    ds = results.dataset_info
    print(f"\n[DATASET INFORMATION]")
    print(f"  Benchmark File:       {ds['dataset_file']}")
    print(f"  Total Samples:        {ds['total_records']:,}")
    print(f"  Normal Records:       {ds['normal_samples']:,} ({100-ds['anomaly_ratio_pct']:.1f}%)")
    print(f"  Synthetic Anomalies:  {ds['anomalous_samples']:,} ({ds['anomaly_ratio_pct']:.1f}%)")

    pri = results.primary_detector
    print(f"\n[PRIMARY DETECTOR: {pri.detector_name}]")
    print(f"  Precision:            {pri.precision * 100:.2f}%  (TP={pri.true_positives}, FP={pri.false_positives})")
    print(f"  Recall:               {pri.recall * 100:.2f}%  (TP={pri.true_positives}, FN={pri.false_negatives})")
    print(f"  F1-Score:             {pri.f1_score * 100:.2f}%")
    print(f"  False Positive Rate:  {pri.false_positive_rate * 100:.2f}%")
    print(f"  Overall Accuracy:     {pri.accuracy * 100:.2f}%")
    print(f"  Avg Latency/Record:   {pri.avg_inference_latency_ms:.4f} ms")

    if results.secondary_detector:
        sec = results.secondary_detector
        print(f"\n[COMPARATIVE DETECTOR: {sec.detector_name}]")
        print(f"  Precision:            {sec.precision * 100:.2f}%  (TP={sec.true_positives}, FP={sec.false_positives})")
        print(f"  Recall:               {sec.recall * 100:.2f}%  (TP={sec.true_positives}, FN={sec.false_negatives})")
        print(f"  F1-Score:             {sec.f1_score * 100:.2f}%")
        print(f"  False Positive Rate:  {sec.false_positive_rate * 100:.2f}%")
        print(f"  Overall Accuracy:     {sec.accuracy * 100:.2f}%")
        print(f"  Avg Latency/Record:   {sec.avg_inference_latency_ms:.4f} ms")

    exp = results.explainability_metrics
    print(f"\n[RULE-BASED EXPLAINABILITY LAYER]")
    print(f"  Evaluated Anomalies:  {exp.total_evaluated_anomalies}")
    print(f"  Explained Anomalies:  {exp.anomalies_with_at_least_one_rule}")
    print(f"  Explanation Coverage: {exp.rule_explanation_coverage_pct:.2f}%")
    print(f"  Avg Rules/Anomaly:    {exp.avg_rules_per_anomaly:.2f} rules")
    print("\n" + "="*70)
    print("NOTE: All above metrics are empirically measured from actual execution.")
    print("="*70 + "\n")

if __name__ == "__main__":
    main()
