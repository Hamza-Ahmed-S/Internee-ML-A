from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from state import app_state
from skill_gap.data import SKILL_CATALOG, INDUSTRY_ROLES
from skill_gap.vectorize import skills_to_text
from skill_gap.matching import match_nearest_role
from skill_gap.gaps import compute_gaps, suggest_trainings

router = APIRouter(prefix="/t5", tags=["t5"])


class SkillsRequest(BaseModel):
    skills: list[str]


@router.get("/skills")
def list_skills():
    return {"skills": SKILL_CATALOG}


@router.post("/analyze")
def analyze(payload: SkillsRequest):
    if app_state.t5_vectorizer is None:
        raise HTTPException(
            status_code=503,
            detail="T5 models are not available (startup training may have failed). Check server logs.",
        )

    text = skills_to_text(payload.skills)
    query_vector = app_state.t5_vectorizer.transform([text])
    matched = match_nearest_role(query_vector, app_state.t5_role_vectors, app_state.t5_role_names)
    matched_role = matched[0]

    gaps = compute_gaps(payload.skills, matched_role, INDUSTRY_ROLES)
    trainings = suggest_trainings(gaps)

    return {
        "matched_role": matched_role,
        "missing_skills": gaps,
        "suggested_trainings": trainings,
    }
