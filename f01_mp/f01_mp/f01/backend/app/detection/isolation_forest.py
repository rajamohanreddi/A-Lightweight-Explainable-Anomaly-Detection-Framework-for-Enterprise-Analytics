"""
Isolation Forest Detector Module
================================
Primary unsupervised anomaly detection engine.
Isolation Forest isolates anomalies by randomly selecting a feature and randomly
selecting a split value between the maximum and minimum values of the selected feature.
Since anomalous enterprise records have distinct feature values, they require fewer
recursive splits to be isolated.

Score Normalization (0–100 Scale):
----------------------------------
Raw Scikit-learn Isolation Forest `decision_function(X)` produces:
  - Positive values for inliers (typical range: +0.01 to +0.25)
  - Negative values for outliers/anomalies (typical range: -0.01 to -0.35)

We calibrate this to an intuitive 0–100 scale using the documented formula:
  anomaly_score = clip(50.0 - (decision_value / 0.25) * 50.0, 0.0, 100.0)

Where:
  - decision_value == 0.00 -> anomaly_score = 50.0 (Decision threshold boundary)
  - decision_value > 0.00  -> anomaly_score < 50.0 (Normal operational inlier)
  - decision_value < 0.00  -> anomaly_score > 50.0 (Anomalous outlier)
"""

import numpy as np
from sklearn.ensemble import IsolationForest
from backend.app.detection.base import BaseAnomalyDetector

class EnterpriseIsolationForest(BaseAnomalyDetector):
    def __init__(
        self,
        n_estimators: int = 150,
        contamination: float = 0.08,
        random_state: int = 42
    ):
        super().__init__(name="isolation_forest")
        self.n_estimators = n_estimators
        self.contamination = contamination
        self.random_state = random_state
        self.model = IsolationForest(
            n_estimators=self.n_estimators,
            contamination=self.contamination,
            random_state=self.random_state,
            n_jobs=-1
        )

    def fit(self, X: np.ndarray) -> "EnterpriseIsolationForest":
        self.model.fit(X)
        self.is_fitted = True
        return self

    def predict(self, X: np.ndarray) -> np.ndarray:
        if not self.is_fitted:
            raise RuntimeError("Isolation Forest model must be fitted before predicting.")
        return self.model.predict(X)

    def decision_function(self, X: np.ndarray) -> np.ndarray:
        if not self.is_fitted:
            raise RuntimeError("Isolation Forest model must be fitted before calling decision_function.")
        return self.model.decision_function(X)

    def compute_anomaly_score_0_to_100(self, X: np.ndarray) -> np.ndarray:
        """
        Converts raw decision function values into a calibrated 0-100 anomaly suspicion score.
        """
        raw_decisions = self.decision_function(X)
        
        # Calibration span: +/- 0.25 covers ~99.5% of empirical decision function values
        scale_span = 0.25
        normalized_scores = 50.0 - (raw_decisions / scale_span) * 50.0
        
        # Round and clip strictly to [0.0, 100.0]
        return np.clip(np.round(normalized_scores, 2), 0.0, 100.0)
