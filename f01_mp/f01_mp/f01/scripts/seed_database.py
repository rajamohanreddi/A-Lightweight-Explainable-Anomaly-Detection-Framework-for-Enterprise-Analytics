"""
Database Seeding Script
=======================
Populates the database with realistic baseline operational telemetry and diverse
injected anomalies to immediately provide a rich dataset for the dashboard and viva demo.
"""

import os
import sys
import pandas as pd
from datetime import datetime, timedelta
import random

# Add workspace root to sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from backend.app.config import settings
from backend.app.database.database import init_db, SessionLocal
from backend.app.database.models import AlertModel
from backend.app.services.analysis_service import AnalysisService
from scripts.train_model import train_and_export_artifacts

def seed_database(num_records: int = 250):
    print("--- 1. Ensuring ML artifacts and baseline rules exist ---")
    if not os.path.exists(settings.MODEL_PATH) or not os.path.exists(settings.RULE_CONFIG_PATH):
        train_and_export_artifacts()

    print("\n--- 2. Initializing Database Schema ---")
    init_db()
    db = SessionLocal()

    # Check if database is already populated
    existing_count = db.query(AlertModel).count()
    if existing_count >= 50:
        print(f"[INFO] Database already contains {existing_count} alert records. Adding new seed records...")

    # Load dataset
    data_path = settings.DATA_PATH
    if not os.path.exists(data_path):
        train_and_export_artifacts()
    
    df = pd.read_csv(data_path)
    
    # Select a mix of normal and anomalous records
    anomalies_df = df[df["is_synthetic_anomaly"] == 1]
    normal_df = df[df["is_synthetic_anomaly"] == 0]

    n_anom = min(len(anomalies_df), 40)
    n_norm = min(len(normal_df), num_records - n_anom)

    selected_df = pd.concat([
        anomalies_df.sample(n=n_anom, random_state=42),
        normal_df.sample(n=n_norm, random_state=42)
    ]).sample(frac=1.0, random_state=42).reset_index(drop=True)

    print(f"\n--- 3. Feeding {len(selected_df)} records through Analysis Service ---")
    service = AnalysisService.get_instance()
    
    now = datetime.utcnow()
    total_seeded = 0
    anomalies_seeded = 0

    for idx, row in selected_df.iterrows():
        rec_dict = row.to_dict()
        # Spread timestamps evenly over the last 48 hours
        minutes_ago = (len(selected_df) - idx) * 11 + random.randint(-5, 5)
        rec_dict["timestamp"] = now - timedelta(minutes=minutes_ago)
        
        # Analyze and persist
        alert_resp, _ = service.analyze_record(rec_dict, persist=True, db=db)
        total_seeded += 1
        if alert_resp.is_anomaly:
            anomalies_seeded += 1

    # Update some older alerts to ACKNOWLEDGED and RESOLVED to demonstrate analyst workflow
    all_alerts = db.query(AlertModel).order_by(AlertModel.timestamp.asc()).all()
    for idx, alert in enumerate(all_alerts):
        if idx < len(all_alerts) * 0.3:
            alert.status = "RESOLVED"
            alert.notes = "Root cause resolved: infrastructure auto-scaled; memory leaks mitigated."
        elif idx < len(all_alerts) * 0.6:
            alert.status = "ACKNOWLEDGED"
            alert.notes = "Incident acknowledged by on-call SRE team; investigating service telemetry."
    db.commit()
    db.close()

    print(f"[OK] Database successfully seeded with {total_seeded} records ({anomalies_seeded} anomalies flagged)!")

if __name__ == "__main__":
    seed_database(num_records=200)
