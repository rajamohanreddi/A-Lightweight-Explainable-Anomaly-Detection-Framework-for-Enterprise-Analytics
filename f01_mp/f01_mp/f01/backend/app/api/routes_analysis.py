"""
Analysis API Routes
===================
Endpoints for real-time synchronous enterprise record analysis and simulation.
"""

import io
import pandas as pd
from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File
from sqlalchemy.orm import Session
from backend.app.database.database import get_db
from backend.app.schemas.enterprise_data import EnterpriseRecordInput
from backend.app.schemas.alert import AlertResponse
from backend.app.services.analysis_service import AnalysisService

router = APIRouter(prefix="", tags=["Analysis & Real-Time Detection"])

@router.post(
    "/analyze",
    response_model=AlertResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Analyze Enterprise Record in Real-Time",
    description="Processes an incoming enterprise telemetry record through preprocessing, Isolation Forest, deterministic rule evaluation, multi-factor scoring, and database persistence."
)
def analyze_record(
    record_input: EnterpriseRecordInput,
    db: Session = Depends(get_db)
):
    try:
        service = AnalysisService.get_instance()
        record_dict = record_input.model_dump()
        response, latency_ms = service.analyze_record(record_dict, persist=True, db=db)
        return response
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error analyzing enterprise record: {str(e)}"
        )

@router.post(
    "/analyze/preview",
    response_model=AlertResponse,
    summary="Preview Anomaly Analysis (Dry Run / Simulator)",
    description="Executes the full detection and explainability pipeline without persisting to the database. Used by the interactive dashboard simulator."
)
def preview_record(
    record_input: EnterpriseRecordInput
):
    try:
        service = AnalysisService.get_instance()
        record_dict = record_input.model_dump()
        response, latency_ms = service.analyze_record(record_dict, persist=False, db=None)
        return response
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error previewing record: {str(e)}"
        )

@router.post(
    "/analysis/upload-dataset",
    summary="Upload & Analyze Custom Telemetry CSV Dataset",
    description="Accepts a multipart/form-data CSV file, runs detection and explainability on every record, persists resulting alerts, and returns summary metrics."
)
async def upload_dataset(
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    if not file.filename.lower().endswith(".csv"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only CSV files (.csv) are supported."
        )

    try:
        contents = await file.read()
        df = pd.read_csv(io.BytesIO(contents))
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Unable to parse CSV file: {str(e)}"
        )

    if df.empty:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Uploaded CSV file contains no data rows."
        )

    service = AnalysisService.get_instance()

    try:
        batch_result = service.analyze_batch(df, persist=True, db=db, max_rows=5000)
        rows_processed = batch_result["rows_processed"]
        anomalies_found = batch_result["anomalies_found"]
        anomaly_rate = batch_result["anomaly_rate_pct"]
        elapsed_sec = round(batch_result["elapsed_ms"] / 1000.0, 2)
        total_rows = batch_result["total_file_rows"]

        scope_msg = f"{rows_processed} records" if rows_processed == total_rows else f"first {rows_processed} of {total_rows} records"
        msg = f"Successfully analyzed {scope_msg} from '{file.filename}' in {elapsed_sec}s. Flagged {anomalies_found} anomalies ({anomaly_rate}%)."

        return {
            "message": msg,
            "filename": file.filename,
            "rows_processed": rows_processed,
            "total_file_rows": total_rows,
            "anomalies_found": anomalies_found,
            "anomaly_rate_pct": anomaly_rate,
            "elapsed_ms": batch_result["elapsed_ms"]
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error processing dataset records: {str(e)}"
        )

