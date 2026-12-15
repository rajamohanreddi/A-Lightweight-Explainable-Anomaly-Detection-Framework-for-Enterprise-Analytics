"""
Evaluation API Routes
=====================
Endpoints for retrieving live experimental evaluation metrics computed against
the synthetic ground-truth evaluation dataset.
"""

from fastapi import APIRouter, HTTPException, status
from backend.app.schemas.dashboard import EvaluationResponse
from backend.app.services.evaluation_service import EvaluationService

router = APIRouter(prefix="/evaluation", tags=["Academic Evaluation & Benchmarking"])

@router.get(
    "",
    response_model=EvaluationResponse,
    summary="Get Objective Evaluation Metrics",
    description="Calculates live Precision, Recall, F1-Score, False Positive Rate, Inference Latency, and Rule Coverage against the ground-truth benchmark dataset."
)
def get_evaluation_metrics():
    try:
        results = EvaluationService.evaluate_pipeline()
        return results
    except FileNotFoundError as fnf:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(fnf)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error evaluating model pipeline: {str(e)}"
        )
