import logging
from pathlib import Path

import redis
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel
from langchain_ollama import ChatOllama

from config import *
from metrics.cache_metrics import CacheMetrics
from cache.prompt_cache import PromptCache
from cache.semantic_cache import SemanticCache
from cache.hybrid_cache import HybridCache

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="Hybrid Cache API")

# Allow the frontend to call this API even if it's ever opened from a
# different origin/port. Lock this down to a specific origin before
# deploying anywhere real.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

FRONTEND_INDEX = Path(__file__).parent / "frontend" / "index.html"

# ---- Wire up the same cache stack app.py uses ----

metrics = CacheMetrics()

llm = ChatOllama(
    model=OLLAMA_CHAT_MODEL,
    temperature=0,
)

redis_client = redis.Redis(
    host=REDIS_HOST,
    port=REDIS_PORT,
    db=REDIS_DB,
    decode_responses=True,
)

prompt_cache = PromptCache(redis_client, metrics)

semantic_cache = SemanticCache(OLLAMA_EMBED_MODEL, FAISS_PATH, metrics)

cache = HybridCache(
    prompt_cache,
    semantic_cache,
    metrics,
    llm,
    SIMILARITY_THRESHOLD,
)


# ---- Schemas ----

class ChatRequest(BaseModel):
    prompt: str


class ChatResponse(BaseModel):
    answer: str
    source: str  # "prompt_cache" | "semantic_cache" | "llm"
    latency: float


# ---- Routes ----

@app.get("/")
def serve_frontend():
    if not FRONTEND_INDEX.exists():
        raise HTTPException(
            status_code=500,
            detail=f"Frontend not found at {FRONTEND_INDEX}",
        )
    return FileResponse(FRONTEND_INDEX)


@app.get("/api/health")
def health():
    return {"status": "ok"}


@app.post("/api/chat", response_model=ChatResponse)
def chat(request: ChatRequest):

    if not request.prompt.strip():
        raise HTTPException(status_code=400, detail="Prompt cannot be empty")

    try:
        result = cache.get(request.prompt)

    except Exception as exc:
        logger.exception("HybridCache.get failed")
        raise HTTPException(status_code=500, detail=str(exc))

    return result


@app.get("/api/metrics")
def get_metrics():
    return metrics.get_report()