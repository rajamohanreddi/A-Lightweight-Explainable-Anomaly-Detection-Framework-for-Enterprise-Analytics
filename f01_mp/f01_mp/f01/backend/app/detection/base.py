"""
Base Anomaly Detector Interface
===============================
Defines the standard contract for unsupervised anomaly detection models
within the enterprise analytics framework.
"""

from abc import ABC, abstractmethod
import numpy as np
import os
import joblib
from typing import Dict, Any, Tuple

class BaseAnomalyDetector(ABC):
    """Abstract base class for all enterprise anomaly detectors."""
    
    def __init__(self, name: str):
        self.name = name
        self.is_fitted = False

    @abstractmethod
    def fit(self, X: np.ndarray) -> "BaseAnomalyDetector":
        """Fits the unsupervised anomaly detection model on feature matrix X."""
        pass

    @abstractmethod
    def predict(self, X: np.ndarray) -> np.ndarray:
        """
        Predicts anomaly flags:
        1 for normal inlier, -1 for anomaly.
        """
        pass

    @abstractmethod
    def decision_function(self, X: np.ndarray) -> np.ndarray:
        """Returns raw model decision function scores."""
        pass

    @abstractmethod
    def compute_anomaly_score_0_to_100(self, X: np.ndarray) -> np.ndarray:
        """
        Converts raw detector output into a standardized, intuitive 0–100 scale:
        - 0 to 49.9: Normal/Inlier behavior (higher means closer to boundary)
        - 50.0 to 100.0: Anomaly suspicion (higher indicates greater abnormality)
        """
        pass

    def is_anomaly(self, X: np.ndarray) -> np.ndarray:
        """Returns boolean array (True if anomalous, False if normal)."""
        preds = self.predict(X)
        return preds == -1

    def save(self, filepath: str) -> None:
        """Serializes detector artifact to disk."""
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        joblib.dump(self, filepath)

    @classmethod
    def load(cls, filepath: str) -> "BaseAnomalyDetector":
        """Loads serialized detector artifact from disk."""
        if not os.path.exists(filepath):
            raise FileNotFoundError(f"Detector artifact not found at: {filepath}")
        return joblib.load(filepath)
