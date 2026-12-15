"""
Detector Factory Module
=======================
Instantiates or loads the appropriate anomaly detector based on system configuration.
"""

import os
from typing import Optional
from backend.app.detection.base import BaseAnomalyDetector
from backend.app.detection.isolation_forest import EnterpriseIsolationForest
from backend.app.detection.lof import EnterpriseLOF
from backend.app.config import settings

class DetectorFactory:
    @staticmethod
    def create_detector(
        detector_type: Optional[str] = None,
        contamination: Optional[float] = None
    ) -> BaseAnomalyDetector:
        d_type = (detector_type or settings.DETECTOR_TYPE).lower()
        cont = contamination if contamination is not None else settings.CONTAMINATION

        if d_type == "isolation_forest":
            return EnterpriseIsolationForest(
                n_estimators=settings.N_ESTIMATORS,
                contamination=cont,
                random_state=settings.RANDOM_STATE
            )
        elif d_type in ("lof", "local_outlier_factor"):
            return EnterpriseLOF(
                contamination=cont
            )
        else:
            raise ValueError(f"Unsupported detector type: '{d_type}'. Must be 'isolation_forest' or 'lof'.")

    @staticmethod
    def load_detector(filepath: Optional[str] = None, detector_type: Optional[str] = None) -> BaseAnomalyDetector:
        d_type = (detector_type or settings.DETECTOR_TYPE).lower()
        path = filepath or (settings.MODEL_PATH if d_type == "isolation_forest" else settings.LOF_MODEL_PATH)
        
        if not os.path.exists(path):
            raise FileNotFoundError(
                f"Model file not found at '{path}'. Please run 'python scripts/train_model.py' to train the detector."
            )
        return BaseAnomalyDetector.load(path)
