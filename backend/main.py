from pathlib import Path
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from state import app_state
from t1_router import router as t1_router
from t2_router import router as t2_router
from t3_router import router as t3_router

FRONTEND_DIR = Path(__file__).resolve().parent.parent / "frontend"

app = FastAPI(title="Internship Tasks Dashboard")


@app.on_event("startup")
def startup():
    app_state.build()


app.include_router(t1_router)
app.include_router(t2_router)
app.include_router(t3_router)

if FRONTEND_DIR.exists():
    app.mount("/", StaticFiles(directory=str(FRONTEND_DIR), html=True), name="frontend")
