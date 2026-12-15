"""
Anomaly Detection Engine Tests
==============================
Unit tests for Isolation Forest, LOF, calibrated 0-100 anomaly scores,
and detector factory functionality.
"""

import pytest
import numpy as np
from backend.app.detection.isolation_forest import EnterpriseIsolationForest
from backend.app.detection.lof import EnterpriseLOF
from backend.app.detection.detector_factory import DetectorFactory

@pytest.fixture
def synthetic_training_matrix():
    np.random.seed(42)
    # Generate 300 normal samples (clustered around 0.0) and 25 outliers (around 8.0)
    normal_data = np.random.normal(loc=0.0, scale=1.0, size=(300, 9))
    outlier_data = np.random.normal(loc=8.0, scale=1.5, size=(25, 9))
    X = np.vstack([normal_data, outlier_data])
    return X

def test_isolation_forest_training_and_scoring(synthetic_training_matrix):
    model = EnterpriseIsolationForest(n_estimators=100, contamination=0.08, random_state=42)
    model.fit(synthetic_training_matrix)
    
    assert model.is_fitted
    
    # Test normal inlier
    inlier = np.zeros((1, 9))
    inlier_pred = model.predict(inlier)[0]
    inlier_score = model.compute_anomaly_score_0_to_100(inlier)[0]
    
    assert inlier_pred == 1  # 1 indicates normal inlier
    assert inlier_score < 50.0  # Normalized score < 50 indicates normal
    
    # Test extreme outlier
    outlier = np.ones((1, 9)) * 12.0
    outlier_pred = model.predict(outlier)[0]
    outlier_score = model.compute_anomaly_score_0_to_100(outlier)[0]
    
    assert outlier_pred == -1  # -1 indicates anomaly
    assert outlier_score >= 50.0  # Normalized score >= 50 indicates anomaly
    assert 0.0 <= outlier_score <= 100.0

def test_lof_detector(synthetic_training_matrix):
    lof = EnterpriseLOF(n_neighbors=15, contamination=0.08)
    lof.fit(synthetic_training_matrix)
    
    assert lof.is_fitted
    
    outlier = np.ones((1, 9)) * 12.0
    outlier_pred = lof.predict(outlier)[0]
    outlier_score = lof.compute_anomaly_score_0_to_100(outlier)[0]
    
    assert outlier_pred == -1
    assert outlier_score >= 50.0

def test_detector_factory():
    if_detector = DetectorFactory.create_detector(detector_type="isolation_forest")
    assert isinstance(if_detector, EnterpriseIsolationForest)
    
    lof_detector = DetectorFactory.create_detector(detector_type="lof")
    assert isinstance(lof_detector, EnterpriseLOF)
    
    with pytest.raises(ValueError):
        DetectorFactory.create_detector(detector_type="unknown_model")
