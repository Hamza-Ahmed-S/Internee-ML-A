from fastapi import APIRouter
from pydantic import BaseModel

from state import app_state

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
    from intern_perf.models import predict_intern

    feature_dict = features.model_dump()
    return {
        "random_forest": predict_intern(app_state.t1_rf_model, feature_dict),
        "xgboost": predict_intern(app_state.t1_xgb_model, feature_dict),
    }
