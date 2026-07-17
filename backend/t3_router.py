from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from state import app_state
from learning_path.models import recommend_courses

router = APIRouter(prefix="/t3", tags=["t3"])


class RecommendRequest(BaseModel):
    intern_id: int
    n: int = 5


@router.get("/interns")
def list_interns():
    if app_state.t3_predicted is None:
        raise HTTPException(
            status_code=503,
            detail="T3 models are not available (startup training may have failed). Check server logs.",
        )

    return {"intern_ids": app_state.t3_interns["intern_id"].tolist()}


@router.post("/recommend")
def recommend(payload: RecommendRequest):
    if app_state.t3_predicted is None:
        raise HTTPException(
            status_code=503,
            detail="T3 models are not available (startup training may have failed). Check server logs.",
        )

    if payload.intern_id not in app_state.t3_matrix.index:
        raise HTTPException(status_code=404, detail=f"Unknown intern_id: {payload.intern_id}")

    recs_df = recommend_courses(
        app_state.t3_predicted,
        app_state.t3_matrix,
        app_state.t3_courses,
        intern_id=payload.intern_id,
        n=payload.n,
    )
    return {"recommendations": recs_df.to_dict(orient="records")}
