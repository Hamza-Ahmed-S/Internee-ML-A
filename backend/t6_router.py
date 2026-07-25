import re

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from state import app_state
from chatbot.retrieval import answer_query
from chatbot.embeddings import embed_texts

router = APIRouter(prefix="/t6", tags=["t6"])

# T6's knowledge base has no greeting entries, so a bare "hello" always
# scores below the similarity threshold and falls back to the generic
# "contact your coordinator" message, which reads as broken in a live demo.
# This is a small dashboard-only patch (not applied to T6's own
# answer_query, to avoid touching that already-tuned retrieval logic again)
# that intercepts obvious greetings before similarity search runs.
_GREETING_PATTERN = re.compile(r"^\s*(hi|hello|hey|hiya|yo|greetings)[\s!.,]*$", re.IGNORECASE)
_GREETING_RESPONSE = (
    "Hello! I'm the internship support assistant. Ask me about tasks, "
    "attendance, stipends, certificates, mentors, or anything else "
    "internship-related."
)


class ChatQuery(BaseModel):
    query: str


@router.post("/chat")
def chat(payload: ChatQuery):
    if app_state.t6_model is None or app_state.t6_kb_vectors is None:
        raise HTTPException(
            status_code=503,
            detail="T6 models are not available (startup training may have failed). Check server logs.",
        )

    if _GREETING_PATTERN.match(payload.query):
        return {
            "query": payload.query,
            "matched_question": None,
            "answer": _GREETING_RESPONSE,
            "similarity": 1.0,
            "source": "greeting",
        }

    def embed_fn(texts):
        return embed_texts(app_state.t6_model, texts)

    return answer_query(
        payload.query,
        app_state.t6_knowledge_base,
        app_state.t6_kb_vectors,
        embed_fn=embed_fn,
        threshold=0.5,
    )
