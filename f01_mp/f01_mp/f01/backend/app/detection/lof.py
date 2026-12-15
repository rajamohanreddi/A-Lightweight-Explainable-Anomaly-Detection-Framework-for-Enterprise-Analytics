"""
Local Outlier Factor (LOF) Detector Module
=========================================
Secondary/comparative unsupervised anomaly detector.
Measures the local deviation of a given enterprise data point with respect to its
k-nearest neighbors. Uses `novelty=True` to allow inference on real-time stream records.

Score Normalization (0–100 Scale):
----------------------------------
With novelty=True, LOF's `decision_function(X)` produces:
  - Higher positive values for dense inliers (~ +0.5 to +2.0)
  - Values near 0.0 near the boundary
  - Negative values for local outliers (down to -3.0 or lower)

We normalize this to a 0–100 scale:
  score = clip(50.0 - (decision_value / 1.5) * 50.0, 0.0, 100.0)
"""

import numpy as np
from sklearn.neighbors import LocalOutlierFactor
from backend.app.detection.base import BaseAnomalyDetector

class EnterpriseLOF(BaseAnomalyDetector):
    def __init__(
        self,
        n_neighbors: int = 20,
        contamination: float = 0.08
    ):
        super().__init__(name="lof")
        self.n_neighbors = n_neighbors
        self.contamination = contamination
        self.model = LocalOutlierFactor(
            n_neighbors=self.n_neighbors,
            contamination=self.contamination,
            novelty=True,
            n_jobs=-1
        )

    def fit(self, X: np.ndarray) -> "EnterpriseLOF":
        self.model.fit(X)
        self.is_fitted = True
        return self

    def predict(self, X: np.ndarray) -> np.ndarray:
        if not self.is_fitted:
            raise RuntimeError("LOF model must be fitted before predicting.")
        return self.model.predict(X)

    def decision_function(self, X: np.ndarray) -> np.ndarray:
        if not self.is_fitted:
            raise RuntimeError("LOF model must be fitted before calling decision_function.")
        return self.model.decision_function(X)

    def compute_anomaly_score_0_to_100(self, X: np.ndarray) -> np.ndarray:
        """
        Converts LOF decision function to standardized 0-100 anomaly score.
        """
        raw_decisions = self.decision_function(X)
        scale_span = 1.5
        normalized_scores = 50.0 - (raw_decisions / scale_span) * 50.0
        return np.clip(np.round(normalized_scores, 2), 0.0, 100.0)
