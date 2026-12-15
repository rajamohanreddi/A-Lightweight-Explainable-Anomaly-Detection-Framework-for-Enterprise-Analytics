"""
Application Configuration Module
================================
Centralized configuration management using Pydantic Settings.
PostgreSQL is the primary database for production, containerized deployments,
and enterprise analytics persistence.
"""

import os
from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import Dict, Any

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", case_sensitive=True, extra="ignore")

    PROJECT_NAME: str = "Enterprise Explainable Anomaly Detection Framework"
    PROJECT_VERSION: str = "1.0.0"
    API_PREFIX: str = "/api"
    
    # Primary Database Configuration: PostgreSQL
    DATABASE_URL: str = os.getenv(
        "DATABASE_URL", 
        "postgresql://postgres:postgrespassword@localhost:5432/enterprise_anomaly_db"
    )
    # Local fallback path if PostgreSQL server is not running on host during local-only dev
    FALLBACK_SQLITE_URL: str = "sqlite:///./enterprise_anomaly.db"
    
    # Machine Learning Detector Configuration
    DETECTOR_TYPE: str = os.getenv("DETECTOR_TYPE", "isolation_forest")  # "isolation_forest" or "lof"
    CONTAMINATION: float = float(os.getenv("ANOMALY_CONTAMINATION", "0.08"))
    N_ESTIMATORS: int = int(os.getenv("N_ESTIMATORS", "150"))
    RANDOM_STATE: int = 42
    
    # Model Artifact Paths
    MODEL_DIR: str = os.getenv("MODEL_DIR", "data/models")
    MODEL_PATH: str = os.getenv("MODEL_PATH", "data/models/isolation_forest.joblib")
    LOF_MODEL_PATH: str = os.getenv("LOF_MODEL_PATH", "data/models/lof_detector.joblib")
    PREPROCESSOR_PATH: str = os.getenv("PREPROCESSOR_PATH", "data/models/preprocessor.joblib")
    RULE_CONFIG_PATH: str = os.getenv("RULE_CONFIG_PATH", "data/models/rule_config.json")
    
    # Data Paths
    DATA_PATH: str = os.getenv("DATA_PATH", "data/synthetic_enterprise_data.csv")
    EVALUATION_DATA_PATH: str = os.getenv("EVALUATION_DATA_PATH", "data/evaluation_data.csv")
    
    # Transparent Composite Scoring Weights (Sum = 1.0)
    WEIGHT_DETECTOR: float = 0.50   # 50% ML detector evidence
    WEIGHT_RULES: float = 0.30      # 30% Domain rule violation severity
    WEIGHT_DEVIATION: float = 0.20   # 20% Peak statistical deviation multiplier
    
    # Severity Boundaries (0 - 100)
    SEVERITY_LOW_MAX: float = 24.99
    SEVERITY_MEDIUM_MAX: float = 49.99
    SEVERITY_HIGH_MAX: float = 74.99

    # JWT Authentication Configuration
    JWT_SECRET_KEY: str = os.getenv(
        "JWT_SECRET_KEY", 
        "enterprise_anomaly_detection_super_secret_jwt_key_2026_change_in_production"
    )
    JWT_ALGORITHM: str = os.getenv("JWT_ALGORITHM", "HS256")
    JWT_ACCESS_TOKEN_EXPIRE_MINUTES: int = int(os.getenv("JWT_ACCESS_TOKEN_EXPIRE_MINUTES", "1440"))

settings = Settings()

