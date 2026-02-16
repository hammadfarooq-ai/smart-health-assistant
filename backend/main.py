"""FastAPI application entrypoint."""
import os
import sys

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from slowapi.middleware import SlowAPIMiddleware

from backend.database import init_db
from backend.limiter import limiter
from backend.api.auth import router as auth_router
from backend.api.symptoms import router as symptoms_router
from backend.api.voice import router as voice_router
from backend.api.history import router as history_router
from backend.api.feedback import router as feedback_router
from backend.api.admin import router as admin_router

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

app = FastAPI(title="Smart Health Assistant API", version="1.0.0")
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)
app.add_middleware(SlowAPIMiddleware)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
async def startup():
    await init_db()


@app.get("/")
async def root():
    return {"service": "Smart Health Assistant API", "docs": "/docs"}


app.include_router(auth_router, prefix="/api")
app.include_router(symptoms_router, prefix="/api")
app.include_router(voice_router, prefix="/api")
app.include_router(history_router, prefix="/api")
app.include_router(feedback_router, prefix="/api")
app.include_router(admin_router, prefix="/api")
