"""
Data Preprocessing Pipeline Module
==================================
Provides consistent, robust preprocessing for enterprise telemetry data.
Ensures unified transformation logic across offline training, batch evaluation,
and real-time single-record API inference.
"""

import numpy as np
import pandas as pd
from typing import List, Dict, Any, Tuple, Optional
from sklearn.preprocessing import StandardScaler
import joblib
import os

NUMERICAL_FEATURES: List[str] = [
    "transaction_amount",
    "transaction_frequency",
    "response_time",
    "cpu_utilization",
    "memory_utilization",
    "error_rate",
    "login_count",
    "request_volume",
    "network_volume"
]

FEATURE_RANGES: Dict[str, Tuple[float, float]] = {
    "transaction_amount": (0.0, 100000.0),
    "transaction_frequency": (0, 1000),
    "response_time": (0.0, 60000.0),
    "cpu_utilization": (0.0, 100.0),
    "memory_utilization": (0.0, 100.0),
    "error_rate": (0.0, 100.0),
    "login_count": (0, 10000),
    "request_volume": (0, 500000),
    "network_volume": (0.0, 10000000.0)
}

class EnterpriseDataPreprocessor:
    """
    Enterprise telemetry data preprocessor.
    Applies schema validation, timestamp feature extraction, missing value imputation,
    and standard feature scaling.
    """
    def __init__(self):
        self.numerical_features = NUMERICAL_FEATURES
        self.scaler = StandardScaler()
        self.is_fitted = False
        self.feature_medians: Dict[str, float] = {}

    def _validate_and_clean_df(self, df: pd.DataFrame) -> pd.DataFrame:
        """Validates columns, bounds, and replaces invalid/missing numerical values."""
        df_clean = df.copy()

        for col in self.numerical_features:
            if col not in df_clean.columns:
                # Fill missing column with default median if available else 0.0
                df_clean[col] = self.feature_medians.get(col, 0.0)
            
            # Coerce to numeric
            df_clean[col] = pd.to_numeric(df_clean[col], errors="coerce")
            
            # Impute NaN/nulls with feature median or 0.0
            median_val = self.feature_medians.get(col, 0.0)
            df_clean[col] = df_clean[col].fillna(median_val)
            
            # Bound within plausible physical limits
            min_val, max_val = FEATURE_RANGES.get(col, (-np.inf, np.inf))
            df_clean[col] = df_clean[col].clip(lower=min_val, upper=max_val)

        return df_clean

    def fit(self, df: pd.DataFrame) -> "EnterpriseDataPreprocessor":
        """Computes statistical baselines (medians, scaling parameters) on training data."""
        # Calculate robust medians
        for col in self.numerical_features:
            if col in df.columns:
                valid_vals = pd.to_numeric(df[col], errors="coerce").dropna()
                self.feature_medians[col] = float(valid_vals.median()) if not valid_vals.empty else 0.0
            else:
                self.feature_medians[col] = 0.0

        cleaned_df = self._validate_and_clean_df(df)
        X_num = cleaned_df[self.numerical_features].values
        self.scaler.fit(X_num)
        self.is_fitted = True
        return self

    def transform(self, df: pd.DataFrame) -> np.ndarray:
        """Transforms DataFrame into scaled feature matrix for model inference."""
        if not self.is_fitted:
            raise RuntimeError("Preprocessor has not been fitted. Call fit() or load a saved artifact.")
        
        cleaned_df = self._validate_and_clean_df(df)
        X_num = cleaned_df[self.numerical_features].values
        return self.scaler.transform(X_num)

    def fit_transform(self, df: pd.DataFrame) -> np.ndarray:
        """Fits preprocessor and transforms DataFrame."""
        return self.fit(df).transform(df)

    def transform_single_record(self, record_dict: Dict[str, Any]) -> np.ndarray:
        """
        Converts a single enterprise record dictionary into a scaled 2D array (1, n_features)
        for low-latency real-time API inference.
        """
        df = pd.DataFrame([record_dict])
        return self.transform(df)

    def save(self, filepath: str) -> None:
        """Persists the preprocessor state to disk."""
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        joblib.dump(self, filepath)

    @classmethod
    def load(cls, filepath: str) -> "EnterpriseDataPreprocessor":
        """Loads a persisted preprocessor instance from disk."""
        if not os.path.exists(filepath):
            raise FileNotFoundError(f"Preprocessor artifact not found at: {filepath}")
        return joblib.load(filepath)
