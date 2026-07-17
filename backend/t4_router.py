from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from state import app_state
from interview_gen.generator import generate_questions

router = APIRouter(prefix="/t4", tags=["t4"])


class InternProfile(BaseModel):
    role: str
    tech_skills: list[str]
    experience_level: str
    focus_topics: list[str]


@router.post("/generate")
def generate(profile: InternProfile):
    if app_state.t4_question_bank is None:
        raise HTTPException(
            status_code=503,
            detail="T4 models are not available (startup training may have failed). Check server logs.",
        )

    try:
        result_df = generate_questions(profile.model_dump(), app_state.t4_question_bank)
    except (RuntimeError, ValueError) as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc

    return {"questions": result_df.to_dict(orient="records")}
