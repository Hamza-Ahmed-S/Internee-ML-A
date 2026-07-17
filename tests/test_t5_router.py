# T_dashboard/tests/test_t5_router.py
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "backend"))

from fastapi.testclient import TestClient
from state import app_state
from main import app

app_state.build()
client = TestClient(app)


def test_t5_skills_returns_catalog():
    response = client.get("/t5/skills")
    assert response.status_code == 200
    data = response.json()
    assert len(data["skills"]) >= 20
    assert "python" in data["skills"]


def test_t5_analyze_returns_matched_role_and_gaps():
    response = client.post("/t5/analyze", json={"skills": ["python", "excel"]})
    assert response.status_code == 200
    data = response.json()
    assert data["matched_role"] in {
        "Data Analyst", "Backend Developer", "ML Engineer",
        "Product Intern", "Designer", "DevOps Intern",
    }
    assert isinstance(data["missing_skills"], list)
    assert isinstance(data["suggested_trainings"], dict)


def test_t5_analyze_empty_skills_still_matches_a_role():
    response = client.post("/t5/analyze", json={"skills": []})
    assert response.status_code == 200
