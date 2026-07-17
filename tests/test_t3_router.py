# T_dashboard/tests/test_t3_router.py
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "backend"))

from fastapi.testclient import TestClient
from state import app_state
from main import app

app_state.build()
client = TestClient(app)


def test_t3_interns_returns_150_ids():
    response = client.get("/t3/interns")
    assert response.status_code == 200
    data = response.json()
    assert len(data["intern_ids"]) == 150
    assert data["intern_ids"][0] == 1


def test_t3_recommend_returns_five_courses_by_default():
    response = client.post("/t3/recommend", json={"intern_id": 1})
    assert response.status_code == 200
    data = response.json()
    assert len(data["recommendations"]) == 5
    for rec in data["recommendations"]:
        assert set(rec.keys()) == {"course_id", "title", "topic", "difficulty", "predicted_score"}


def test_t3_recommend_respects_n_param():
    response = client.post("/t3/recommend", json={"intern_id": 1, "n": 3})
    assert response.status_code == 200
    assert len(response.json()["recommendations"]) == 3


def test_t3_recommend_rejects_unknown_intern_id():
    response = client.post("/t3/recommend", json={"intern_id": 99999})
    assert response.status_code == 404
