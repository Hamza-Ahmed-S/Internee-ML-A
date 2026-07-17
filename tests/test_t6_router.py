# T_dashboard/tests/test_t6_router.py
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "backend"))

from fastapi.testclient import TestClient
from state import app_state
from main import app

app_state.build()
client = TestClient(app)


def test_t6_chat_returns_matched_answer():
    response = client.post("/t6/chat", json={"query": "How do I submit my weekly tasks?"})
    assert response.status_code == 200
    data = response.json()
    assert data["source"] == "faq"
    assert data["matched_question"] == "How do I submit my weekly tasks?"


def test_t6_chat_falls_back_for_unrelated_query():
    response = client.post("/t6/chat", json={"query": "What is the capital of France?"})
    assert response.status_code == 200
    data = response.json()
    assert data["source"] == "fallback"
