"""
Model Training & Statistical Baseline Initialization Script
============================================================
Trains the primary Isolation Forest and comparative LOF anomaly detection models,
fits the data preprocessor, computes dynamic statistical rule thresholds from normal
enterprise operations, and persists serialized model artifacts to disk.
"""

import os
import sys
import argparse
import pandas as pd

# Add workspace root to sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from backend.app.config import settings
from backend.app.preprocessing.pipeline import EnterpriseDataPreprocessor
from backend.app.detection.isolation_forest import EnterpriseIsolationForest
from backend.app.detection.lof import EnterpriseLOF
from backend.app.rules.rule_config import RuleThresholds
from scripts.generate_data import generate_enterprise_dataset

def train_and_export_artifacts(
    data_path: str = "data/synthetic_enterprise_data.csv",
    output_dir: str = "data/models",
    n_samples_if_missing: int = 6000
):
    os.makedirs(output_dir, exist_ok=True)
    os.makedirs("data", exist_ok=True)

    # 1. Ensure Dataset Exists
    if not os.path.exists(data_path):
        print(f"Dataset not found at '{data_path}'. Generating synthetic enterprise telemetry dataset...")
        df = generate_enterprise_dataset(n_samples=n_samples_if_missing, anomaly_ratio=0.08, random_seed=42)
        df.to_csv(data_path, index=False)
        
        eval_df = df.iloc[int(len(df)*0.7):].copy()
        eval_df.to_csv("data/evaluation_data.csv", index=False)
        print(f"[OK] Saved generated dataset to {data_path} and evaluation dataset to data/evaluation_data.csv")
    else:
        df = pd.read_csv(data_path)
        print(f"[OK] Loaded dataset from {data_path} ({len(df)} records)")

    # Unsupervised Training: Train models on training partition
    train_size = int(len(df) * 0.7)
    train_df = df.iloc[:train_size].copy()

    # 2. Compute Statistical Baseline Rule Thresholds
    print("\n--- 1. Computing Statistical Baseline Rule Thresholds ---")
    thresholds = RuleThresholds.compute_from_dataframe(train_df, percentile=98.0)
    rule_config_path = os.path.join(output_dir, "rule_config.json")
    thresholds.save(rule_config_path)
    print(f"[OK] Rule thresholds saved to: {rule_config_path}")
    print(f"     Transaction Max:      ${thresholds.transaction_amount_max:,.2f}")
    print(f"     Transaction Freq Max: {thresholds.transaction_frequency_max:.0f} txn/min")
    print(f"     Response Time Max:    {thresholds.response_time_max:.1f} ms")
    print(f"     CPU Saturation Max:   {thresholds.cpu_utilization_max:.1f}%")
    print(f"     Memory Saturation Max:{thresholds.memory_utilization_max:.1f}%")
    print(f"     Error Rate Max:       {thresholds.error_rate_max:.2f}%")
    print(f"     Login Activity Max:   {thresholds.login_count_max:.0f} logins/min")
    print(f"     Request Volume Max:   {thresholds.request_volume_max:,.0f} req/min")

    # 3. Fit and Export Data Preprocessor
    print("\n--- 2. Fitting Data Preprocessing Pipeline ---")
    preprocessor = EnterpriseDataPreprocessor()
    X_train_scaled = preprocessor.fit_transform(train_df)
    preprocessor_path = os.path.join(output_dir, "preprocessor.joblib")
    preprocessor.save(preprocessor_path)
    print(f"[OK] Preprocessor saved to: {preprocessor_path}")
    print(f"     Feature matrix shape: {X_train_scaled.shape}")

    # 4. Train Primary Anomaly Detector (Isolation Forest)
    print("\n--- 3. Training Primary Detector (Isolation Forest) ---")
    iso_forest = EnterpriseIsolationForest(
        n_estimators=settings.N_ESTIMATORS,
        contamination=settings.CONTAMINATION,
        random_state=settings.RANDOM_STATE
    )
    iso_forest.fit(X_train_scaled)
    iso_path = os.path.join(output_dir, "isolation_forest.joblib")
    iso_forest.save(iso_path)
    print(f"[OK] Isolation Forest model trained and saved to: {iso_path}")

    # 5. Train Secondary/Comparative Anomaly Detector (LOF)
    print("\n--- 4. Training Comparative Detector (Local Outlier Factor) ---")
    lof = EnterpriseLOF(
        n_neighbors=20,
        contamination=settings.CONTAMINATION
    )
    lof.fit(X_train_scaled)
    lof_path = os.path.join(output_dir, "lof_detector.joblib")
    lof.save(lof_path)
    print(f"[OK] LOF model fitted and saved to: {lof_path}")

    print("\n=======================================================")
    print("[SUCCESS] All model artifacts & baseline rules successfully trained and exported!")
    print("=======================================================")

if __name__ == "__main__":
    train_and_export_artifacts()
