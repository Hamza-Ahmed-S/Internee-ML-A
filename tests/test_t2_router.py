# T_dashboard/tests/test_t2_router.py
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "backend"))

from fastapi.testclient import TestClient
from state import app_state
from main import app

app_state.build()
client = TestClient(app)


def test_t2_analyze_returns_sentiment_and_topics():
    response = client.post("/t2/analyze", json={"text": "My mentor was excellent and really helped me grow."})
    assert response.status_code == 200
    data = response.json()
    assert data["sentiment"] in {"positive", "negative", "neutral"}
    assert "mentorship" in data["topics"]


def test_t2_analyze_rejects_empty_body():
    response = client.post("/t2/analyze", json={})
    assert response.status_code == 422
