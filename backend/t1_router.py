from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from state import app_state
from intern_perf.models import predict_intern

router = APIRouter(prefix="/t1", tags=["t1"])


class InternFeatures(BaseModel):
    completion_rate: float
    feedback_rating: float
    attendance_rate: float
    tasks_completed: float
    avg_task_complexity: float
    tenure_weeks: float
    mentor_rating: float


@router.post("/predict")
def predict(features: InternFeatures):
    if app_state.t1_rf_model is None or app_state.t1_xgb_model is None:
        raise HTTPException(
            status_code=503,
            detail="T1 models are not available (startup training may have failed). Check server logs.",
        )

    feature_dict = features.model_dump()
    return {
        "random_forest": predict_intern(app_state.t1_rf_model, feature_dict),
        "xgboost": predict_intern(app_state.t1_xgb_model, feature_dict),
    }
