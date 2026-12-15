"""
Enterprise Explainable Anomaly Detection Backend Application
============================================================
FastAPI main entrypoint providing REST endpoints for real-time telemetry anomaly
detection, deterministic rule-based justification, alert scoring, and analytics.
"""

from contextlib import asynccontextmanager
from fastapi import FastAPI, Request, Depends, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import time

from backend.app.config import settings
from backend.app.database.database import init_db, SessionLocal
from backend.app.services.analysis_service import AnalysisService
from backend.app.auth.routes_auth import router as auth_router
from backend.app.auth.security import get_current_user, hash_password
from backend.app.auth.models import User
from backend.app.api.routes_analysis import router as analysis_router
from backend.app.api.routes_alerts import router as alerts_router
from backend.app.api.routes_dashboard import router as dashboard_router
from backend.app.api.routes_evaluation import router as evaluation_router

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application startup and shutdown event lifecycle."""
    print("[STARTUP] Initializing database tables...")
    init_db()

    # Seed default demonstration user if none exists
    try:
        db = SessionLocal()
        default_email = "admin@enterprise.ai"
        if not db.query(User).filter(User.email == default_email).first():
            demo_user = User(
                email=default_email,
                hashed_password=hash_password("Admin@12345")
            )
            db.add(demo_user)
            db.commit()
            print(f"[STARTUP] Seeded default demonstration account: {default_email} / Admin@12345")
        db.close()
    except Exception as e:
        print(f"[STARTUP] [WARN] Note on default account seeding: {e}")
    
    print("[STARTUP] Initializing Machine Learning & Rule-Based Justification pipeline...")
    service = AnalysisService.get_instance()
    if service.is_ready:
        print("[STARTUP] Anomaly Detection & Explainability pipeline successfully initialized.")
    else:
        print("[STARTUP] [WARN] Pipeline initialized in baseline mode (artifacts will be loaded when generated).")
    
    yield
    print("[SHUTDOWN] Enterprise Anomaly Detection backend gracefully stopped.")


app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.PROJECT_VERSION,
    description=(
        "A Lightweight Explainable Anomaly Detection Framework for Enterprise Analytics. "
        "Performs real-time anomaly detection using Isolation Forest, deterministic "
        "rule-based explanations without black-box models, and transparent multi-factor alert scoring."
    ),
    docs_url="/api/docs",
    redoc_url="/api/redoc",
    openapi_url="/api/openapi.json",
    lifespan=lifespan
)

# Configure Cross-Origin Resource Sharing (CORS)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allows all origins for seamless local dev & Docker networking
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Custom Middleware for API request timing
@app.middleware("http")
async def add_process_time_header(request: Request, call_next):
    start_time = time.perf_counter()
    response = await call_next(request)
    process_time_ms = (time.perf_counter() - start_time) * 1000.0
    response.headers["X-Process-Time-Ms"] = f"{process_time_ms:.2f}"
    return response

# Root & Health Check Endpoints
@app.get(
    "/api/health",
    tags=["System Health"],
    summary="System Health Check",
    description="Returns backend operational status, model pipeline readiness, and database engine type."
)
def health_check():
    service = AnalysisService.get_instance()
    return {
        "status": "healthy",
        "service": settings.PROJECT_NAME,
        "version": settings.PROJECT_VERSION,
        "pipeline_ready": service.is_ready,
        "primary_detector": settings.DETECTOR_TYPE,
        "database_backend": "postgresql" if "postgresql" in settings.DATABASE_URL else "sqlite"
    }

@app.get(
    "/",
    include_in_schema=False
)
def root_redirect():
    return {
        "message": "Enterprise Explainable Anomaly Detection API is running.",
        "documentation": "/api/docs",
        "health": "/api/health"
    }

# Register Authentication Router (public endpoints: /login, /register; protected: /me)
app.include_router(auth_router, prefix=settings.API_PREFIX)

# Register Protected Core API Routers
app.include_router(
    analysis_router, 
    prefix=settings.API_PREFIX, 
    dependencies=[Depends(get_current_user)]
)
app.include_router(
    alerts_router, 
    prefix=settings.API_PREFIX, 
    dependencies=[Depends(get_current_user)]
)
app.include_router(
    dashboard_router, 
    prefix=settings.API_PREFIX, 
    dependencies=[Depends(get_current_user)]
)
app.include_router(
    evaluation_router, 
    prefix=settings.API_PREFIX, 
    dependencies=[Depends(get_current_user)]
)

if __name__ == "__main__":

    import uvicorn
    uvicorn.run("backend.app.main:app", host="0.0.0.0", port=8000, reload=True)
