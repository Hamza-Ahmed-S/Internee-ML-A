from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from state import app_state
from chatbot.retrieval import answer_query
from chatbot.embeddings import embed_texts

router = APIRouter(prefix="/t6", tags=["t6"])


class ChatQuery(BaseModel):
    query: str


@router.post("/chat")
def chat(payload: ChatQuery):
    if app_state.t6_model is None or app_state.t6_kb_vectors is None:
        raise HTTPException(
            status_code=503,
            detail="T6 models are not available (startup training may have failed). Check server logs.",
        )

    def embed_fn(texts):
        return embed_texts(app_state.t6_model, texts)

    return answer_query(
        payload.query,
        app_state.t6_knowledge_base,
        app_state.t6_kb_vectors,
        embed_fn=embed_fn,
        threshold=0.5,
    )
