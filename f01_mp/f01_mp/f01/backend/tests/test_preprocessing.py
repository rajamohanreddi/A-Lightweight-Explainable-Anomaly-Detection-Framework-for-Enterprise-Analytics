"""
Preprocessing Pipeline Tests
============================
Unit tests for data validation, cleaning, missing value imputation,
feature scaling, and artifact serialization.
"""

import pytest
import numpy as np
import pandas as pd
import tempfile
import os
from backend.app.preprocessing.pipeline import EnterpriseDataPreprocessor, NUMERICAL_FEATURES

@pytest.fixture
def sample_training_df():
    data = {
        "transaction_amount": [50.0, 120.0, 200.0, 80.0, 150.0],
        "transaction_frequency": [2, 3, 4, 1, 3],
        "response_time": [80.0, 120.0, 150.0, 90.0, 110.0],
        "cpu_utilization": [25.0, 35.0, 45.0, 30.0, 40.0],
        "memory_utilization": [40.0, 50.0, 55.0, 45.0, 50.0],
        "error_rate": [0.1, 0.2, 0.5, 0.0, 0.3],
        "login_count": [2, 4, 5, 1, 3],
        "request_volume": [100, 150, 200, 120, 180],
        "network_volume": [500.0, 700.0, 900.0, 600.0, 800.0]
    }
    return pd.DataFrame(data)

def test_preprocessor_fit_transform(sample_training_df):
    preprocessor = EnterpriseDataPreprocessor()
    X = preprocessor.fit_transform(sample_training_df)
    
    assert preprocessor.is_fitted
    assert X.shape == (len(sample_training_df), len(NUMERICAL_FEATURES))
    # Standard scaled features should have approximately zero mean
    np.testing.assert_allclose(X.mean(axis=0), 0.0, atol=1e-7)

def test_preprocessor_handles_missing_and_invalid_values(sample_training_df):
    preprocessor = EnterpriseDataPreprocessor()
    preprocessor.fit(sample_training_df)

    dirty_record = {
        "transaction_amount": "invalid_number",  # Should be coerced and imputed with median
        "cpu_utilization": None,                # Should be imputed
        "memory_utilization": 150.0,            # Should be clipped to 100.0
        "login_count": -5                       # Should be clipped to 0
    }

    X_single = preprocessor.transform_single_record(dirty_record)
    assert X_single.shape == (1, len(NUMERICAL_FEATURES))
    assert not np.isnan(X_single).any()

def test_preprocessor_save_and_load(sample_training_df):
    preprocessor = EnterpriseDataPreprocessor()
    preprocessor.fit(sample_training_df)
    
    with tempfile.TemporaryDirectory() as tmp_dir:
        tmp_path = os.path.join(tmp_dir, "test_preprocessor.joblib")
        preprocessor.save(tmp_path)
        
        loaded = EnterpriseDataPreprocessor.load(tmp_path)
        assert loaded.is_fitted
        assert loaded.feature_medians == preprocessor.feature_medians
        
        test_rec = {"transaction_amount": 100.0}
        orig_res = preprocessor.transform_single_record(test_rec)
        load_res = loaded.transform_single_record(test_rec)
        np.testing.assert_array_equal(orig_res, load_res)
