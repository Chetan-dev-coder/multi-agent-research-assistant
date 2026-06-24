"""
FastAPI backend — exposes the multi-agent research pipeline via REST.
"""
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from loguru import logger
import uvicorn

from api.models import ResearchRequest, ResearchResponse, IngestRequest, HealthResponse
from api.routes import router
from config import settings


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Starting Multi-Agent Research Assistant API")
    yield
    logger.info("Shutting down")


app = FastAPI(
    title="Multi-Agent Research Assistant",
    description=(
        "A LangGraph-powered multi-agent system using Anthropic Claude for "
        "web research, summarization, and fact validation."
    ),
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router, prefix="/api/v1")


@app.get("/health", response_model=HealthResponse, tags=["Health"])
async def health():
    return HealthResponse(status="ok", version="1.0.0")


if __name__ == "__main__":
    uvicorn.run(
        "api.main:app",
        host=settings.api_host,
        port=settings.api_port,
        reload=settings.app_env == "development",
    )
