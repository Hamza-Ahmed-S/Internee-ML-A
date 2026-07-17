# T_dashboard/tests/test_t4_router.py
import sys
from pathlib import Path
from unittest.mock import patch
import pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "backend"))

from fastapi.testclient import TestClient
from state import app_state
from main import app

app_state.build()
client = TestClient(app)

SAMPLE_PROFILE = {
    "role": "Data Analyst Intern",
    "tech_skills": ["Python", "SQL"],
    "experience_level": "beginner",
    "focus_topics": ["data cleaning", "visualization"],
}

VALID_RESPONSE = (
    '[{"question": "How would you clean a messy dataset?", "category": "technical", "difficulty": "beginner"}]'
)


@patch("interview_gen.generator.call_openrouter")
def test_t4_generate_returns_questions(mock_call):
    mock_call.return_value = VALID_RESPONSE
    response = client.post("/t4/generate", json=SAMPLE_PROFILE)
    assert response.status_code == 200
    data = response.json()
    assert len(data["questions"]) == 1
    assert data["questions"][0]["question"] == "How would you clean a messy dataset?"


@patch("interview_gen.generator.call_openrouter", side_effect=RuntimeError("OPENROUTER_API_KEY is not set."))
def test_t4_generate_returns_502_on_missing_key(mock_call):
    response = client.post("/t4/generate", json=SAMPLE_PROFILE)
    assert response.status_code == 502
    assert "OPENROUTER_API_KEY" in response.json()["detail"]
