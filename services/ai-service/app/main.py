import os
from contextlib import asynccontextmanager

from fastapi import FastAPI
from redis.asyncio import Redis

from app.routers.analyze import analyzeRouter


@asynccontextmanager
async def lifespan(app: FastAPI):
    # ---startup-----
    redis_url = os.environ.get("REDIS_URL", "redis://localhost:6379/0")
    try:
        app.state.redis = Redis.from_url(
            redis_url, decode_responses=True, socket_connect_timeout=5, socket_timeout=5
        )
    except Exception as e:
        app.state.redis = None
        print(f"Warning: Redis unavailable at startup: {e}")

    yield
    # ---shutdown----
    if app.state.redis is not None:
        await app.state.redis.aclose()


app = FastAPI(
    title="Knowledge-engine AI service",
    description="AI processing service for the knowledge engine.",
    version="0.1.0",
    lifespan=lifespan,
)


@app.get("/")
async def root():
    return {"message": "Knowledge Engine AI service", "status": "running"}


@app.get("/health")
async def healthCheck():
    return {"status": "healthy", "service": "AI-service"}


app.include_router(analyzeRouter)
