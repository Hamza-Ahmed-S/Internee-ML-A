import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "backend"))

from fastapi.testclient import TestClient
from state import app_state
from main import app

app_state.build()
client = TestClient(app)

SAMPLE_INTERN = {
    "completion_rate": 80,
    "feedback_rating": 4,
    "attendance_rate": 95,
    "tasks_completed": 18,
    "avg_task_complexity": 3,
    "tenure_weeks": 10,
    "mentor_rating": 4,
}


def test_t1_predict_returns_both_models():
    response = client.post("/t1/predict", json=SAMPLE_INTERN)
    assert response.status_code == 200
    data = response.json()
    assert set(data.keys()) == {"random_forest", "xgboost"}
    for model_result in data.values():
        assert "predicted_score" in model_result
        assert "category" in model_result
        assert 0 <= model_result["predicted_score"] <= 100
        assert model_result["category"] in {"struggling", "on-track", "excel"}


def test_t1_predict_rejects_missing_field():
    incomplete = dict(SAMPLE_INTERN)
    del incomplete["completion_rate"]
    response = client.post("/t1/predict", json=incomplete)
    assert response.status_code == 422
