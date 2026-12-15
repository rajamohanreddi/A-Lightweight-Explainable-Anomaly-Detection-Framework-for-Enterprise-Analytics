"""
Rule Configuration & Dynamic Baseline Module
============================================
Defines deterministic statistical threshold boundaries for enterprise telemetry features.
Thresholds can be dynamically computed from normal operational baseline training data
(e.g., mean + k*std or 98th percentile) or customized via configuration.
"""

import json
import os
import numpy as np
import pandas as pd
from typing import Dict, Any, Optional
from pydantic import BaseModel, Field

class RuleThresholds(BaseModel):
    transaction_amount_max: float = Field(default=800.0, description="Max normal transaction amount ($)")
    transaction_frequency_max: float = Field(default=6.0, description="Max normal transaction frequency (txn/min)")
    response_time_max: float = Field(default=300.0, description="Max normal latency (ms)")
    cpu_utilization_max: float = Field(default=80.0, description="Max normal CPU utilization (%)")
    memory_utilization_max: float = Field(default=82.0, description="Max normal memory utilization (%)")
    error_rate_max: float = Field(default=5.0, description="Max normal service error rate (%)")
    login_count_max: float = Field(default=12.0, description="Max normal login count (logins/min)")
    request_volume_max: float = Field(default=500.0, description="Max normal request volume (req/min)")
    network_volume_max: float = Field(default=3000.0, description="Max normal network throughput (KB/s)")
    
    # Statistical metadata
    baseline_sample_size: int = Field(default=0, description="Number of baseline samples used")
    computation_method: str = Field(default="percentile_98_with_clipping", description="Method used to establish thresholds")

    def to_dict(self) -> Dict[str, Any]:
        return self.model_dump()

    def save(self, filepath: str) -> None:
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        with open(filepath, "w") as f:
            json.dump(self.model_dump(), f, indent=2)

    @classmethod
    def load(cls, filepath: str) -> "RuleThresholds":
        if not os.path.exists(filepath):
            # Return sensible baseline defaults if not yet generated
            return cls()
        with open(filepath, "r") as f:
            data = json.load(f)
        return cls(**data)

    @classmethod
    def compute_from_dataframe(cls, df: pd.DataFrame, percentile: float = 98.0) -> "RuleThresholds":
        """
        Dynamically computes statistical upper-bound normal thresholds from training data.
        Uses 98th percentile on normal enterprise observations.
        """
        # Filter to normal observations if label is present, else use full baseline
        if "is_synthetic_anomaly" in df.columns:
            normal_df = df[df["is_synthetic_anomaly"] == 0]
        else:
            normal_df = df

        def get_stat_bound(col: str, default: float, min_floor: float) -> float:
            if col not in normal_df.columns:
                return default
            vals = pd.to_numeric(normal_df[col], errors="coerce").dropna()
            if len(vals) < 10:
                return default
            # 98th percentile provides a robust boundary for normal enterprise operations
            pct_val = float(np.percentile(vals, percentile))
            # Mean + 3 std deviation
            mean_std_val = float(vals.mean() + 3.0 * vals.std())
            bound = max(pct_val, mean_std_val, min_floor)
            return round(bound, 2)

        return cls(
            transaction_amount_max=get_stat_bound("transaction_amount", 800.0, 500.0),
            transaction_frequency_max=get_stat_bound("transaction_frequency", 6.0, 5.0),
            response_time_max=get_stat_bound("response_time", 300.0, 250.0),
            cpu_utilization_max=min(get_stat_bound("cpu_utilization", 80.0, 75.0), 85.0),
            memory_utilization_max=min(get_stat_bound("memory_utilization", 82.0, 75.0), 85.0),
            error_rate_max=get_stat_bound("error_rate", 5.0, 3.5),
            login_count_max=get_stat_bound("login_count", 12.0, 10.0),
            request_volume_max=get_stat_bound("request_volume", 500.0, 400.0),
            network_volume_max=get_stat_bound("network_volume", 3000.0, 2000.0),
            baseline_sample_size=len(normal_df),
            computation_method=f"percentile_{percentile:.1f}_and_3sigma_hybrid"
        )
