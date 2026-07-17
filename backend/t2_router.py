from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from state import app_state
from feedback_sentiment.models import predict_feedback

router = APIRouter(prefix="/t2", tags=["t2"])


class FeedbackText(BaseModel):
    text: str


@router.post("/analyze")
def analyze(payload: FeedbackText):
    if app_state.t2_model is None or app_state.t2_vectorizer is None:
        raise HTTPException(
            status_code=503,
            detail="T2 models are not available (startup training may have failed). Check server logs.",
        )

    result = predict_feedback(app_state.t2_model, app_state.t2_vectorizer, payload.text)
    return {"sentiment": result["sentiment"], "topics": result["topics"]}
