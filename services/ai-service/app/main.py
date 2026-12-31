import logging
import os
from contextlib import asynccontextmanager

from fastapi import FastAPI
from redis.asyncio import Redis

from app.routers.analyze import analyzeRouter


@asynccontextmanager
async def lifespan(app: FastAPI):
    redis_url = os.getenv(
        "REDIS_URL",
        "redis://localhost:6379/0",
    )

    # Create one shared Redis client for the application.
    # Redis connects lazily when a command is executed.
    app.state.redis = Redis.from_url(
        redis_url,
        decode_responses=True,
        socket_connect_timeout=2,
        socket_timeout=2,
        health_check_interval=30,
    )

    try:
        yield
    finally:
        await app.state.redis.aclose()

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)   


app = FastAPI(
    title="Knowledge-engine AI service",
    description="AI processing service for the knowledge engine.",
    version="0.1.0",
    lifespan=lifespan,
)


@app.get("/")
async def root():
    return {
        "message": "Knowledge Engine AI service",
        "status": "running",
    }


@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "service": "AI-service",
    }


app.include_router(analyzeRouter)
