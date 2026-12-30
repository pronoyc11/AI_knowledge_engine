from fastapi import FastAPI

from app.routers.analyze import analyzeRouter

app = FastAPI(
    title="Knowledge-engine AI service",
    description="AI processing service for the knowledge engine.",
    version="0.1.0",
)


@app.get("/")
async def root():
    return {"message": "Knowledge Engine AI service", "status": "running"}


@app.get("/health")
async def healthCheck():
    return {"status": "healthy", "service": "AI-service"}


app.include_router(analyzeRouter)
