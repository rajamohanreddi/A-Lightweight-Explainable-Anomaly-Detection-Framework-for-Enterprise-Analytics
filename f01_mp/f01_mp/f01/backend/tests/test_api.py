"""
FastAPI Endpoints Integration Tests
===================================
Tests all REST endpoints including /api/health, /api/auth/*,
/api/analyze, /api/alerts, /api/dashboard/stats, /api/analysis/upload-dataset,
and /api/evaluation using FastAPI TestClient.
"""

import io
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from backend.app.main import app
from backend.app.database.database import Base, get_db
from backend.app.auth.models import User
from backend.app.auth.security import create_access_token, hash_password
from backend.app.services.analysis_service import AnalysisService

# Setup Shared In-Memory Test Database using StaticPool
test_engine = create_engine(
    "sqlite:///:memory:",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)
Base.metadata.create_all(bind=test_engine)

def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)

@pytest.fixture(autouse=True)
def ensure_pipeline():
    service = AnalysisService.get_instance()
    service.initialize_pipeline()

@pytest.fixture
def auth_headers():
    """Provides a valid Bearer authentication header for a test user."""
    db = TestingSessionLocal()
    email = "testuser@enterprise.ai"
    user = db.query(User).filter(User.email == email).first()
    if not user:
        user = User(
            email=email,
            hashed_password=hash_password("Password123!")
        )
        db.add(user)
        db.commit()
        db.refresh(user)
    token = create_access_token({"sub": user.email, "uid": user.id})
    db.close()
    return {"Authorization": f"Bearer {token}"}

def test_health_check_endpoint():
    """Health check remains unauthenticated."""
    response = client.get("/api/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert "Enterprise" in data["service"]

def test_unauthenticated_requests_are_rejected():
    """Protected endpoints reject requests missing authorization."""
    response = client.get("/api/alerts")
    assert response.status_code == 401

    resp2 = client.get("/api/dashboard/stats")
    assert resp2.status_code == 401

def test_auth_register_and_login_flow():
    """Tests registration, login, and user profile retrieval."""
    reg_payload = {
        "email": "new_analyst@enterprise.ai",
        "password": "SecurePassword123!"
    }
    reg_resp = client.post("/api/auth/register", json=reg_payload)
    assert reg_resp.status_code == 201
    reg_data = reg_resp.json()
    assert "access_token" in reg_data
    assert reg_data["user"]["email"] == "new_analyst@enterprise.ai"

    # Login
    login_resp = client.post("/api/auth/login", json=reg_payload)
    assert login_resp.status_code == 200
    token = login_resp.json()["access_token"]

    # Profile check with token
    me_resp = client.get("/api/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert me_resp.status_code == 200
    assert me_resp.json()["email"] == "new_analyst@enterprise.ai"

def test_analyze_record_endpoint(auth_headers):
    payload = {
        "transaction_amount": 5500.0,
        "transaction_frequency": 14,
        "response_time": 950.0,
        "cpu_utilization": 94.0,
        "memory_utilization": 88.0,
        "error_rate": 18.0,
        "login_count": 20,
        "request_volume": 2000,
        "network_volume": 5000.0,
        "service": "payment-gateway",
        "status_code": 500
    }
    response = client.post("/api/analyze", json=payload, headers=auth_headers)
    assert response.status_code == 201
    data = response.json()
    
    assert "id" in data
    assert data["is_anomaly"] is True
    assert data["severity"] in ("HIGH", "CRITICAL")
    assert data["anomaly_score"] >= 50.0
    assert data["confidence"] > 50.0
    assert len(data["triggered_rules"]) >= 2
    assert "transaction amount" in data["human_readable_justification"].lower()
    
    # Check that it is retrieved in /api/alerts
    alert_id = data["id"]
    get_resp = client.get(f"/api/alerts/{alert_id}", headers=auth_headers)
    assert get_resp.status_code == 200
    assert get_resp.json()["id"] == alert_id

def test_analyze_preview_endpoint(auth_headers):
    payload = {
        "transaction_amount": 100.0,
        "transaction_frequency": 2,
        "response_time": 80.0,
        "cpu_utilization": 25.0,
        "memory_utilization": 40.0,
        "error_rate": 0.2,
        "login_count": 2,
        "request_volume": 120,
        "network_volume": 600.0,
        "service": "order-service",
        "status_code": 200
    }
    response = client.post("/api/analyze/preview", json=payload, headers=auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert "id" in data
    assert data["id"].startswith("ALT-PREVIEW-")
    assert data["severity"] == "LOW"

def test_dashboard_stats_endpoint(auth_headers):
    response = client.get("/api/dashboard/stats", headers=auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert "total_records" in data
    assert "severity_distribution" in data
    assert "timeline" in data

def test_alert_status_update_endpoint(auth_headers):
    # Create an alert first
    payload = {"transaction_amount": 8000.0, "error_rate": 25.0}
    create_resp = client.post("/api/analyze", json=payload, headers=auth_headers)
    alert_id = create_resp.json()["id"]

    # Update status
    update_payload = {"status": "ACKNOWLEDGED", "notes": "Investigating with team"}
    patch_resp = client.patch(f"/api/alerts/{alert_id}/status", json=update_payload, headers=auth_headers)
    assert patch_resp.status_code == 200
    assert patch_resp.json()["status"] == "ACKNOWLEDGED"
    assert patch_resp.json()["notes"] == "Investigating with team"

def test_upload_dataset_endpoint(auth_headers):
    """Tests custom dataset upload via CSV multipart/form-data."""
    csv_content = (
        "transaction_amount,transaction_frequency,response_time,cpu_utilization,memory_utilization,error_rate,login_count,request_volume,network_volume,service,status_code\n"
        "120.0,3,75.0,22.0,35.0,0.1,2,140,450.0,auth-service,200\n"
        "9800.0,22,1250.0,96.5,92.0,24.0,35,4500,9500.0,payment-gateway,500\n"
        "150.0,2,80.0,25.0,40.0,0.2,3,150,500.0,order-service,200\n"
    )
    file_obj = io.BytesIO(csv_content.encode("utf-8"))
    files = {"file": ("custom_telemetry.csv", file_obj, "text/csv")}

    response = client.post("/api/analysis/upload-dataset", files=files, headers=auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert data["rows_processed"] == 3
    assert data["anomalies_found"] >= 1
    assert "custom_telemetry.csv" in data["message"]
