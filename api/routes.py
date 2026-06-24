"""
API route definitions.
"""
from fastapi import APIRouter, HTTPException
from loguru import logger

from api.models import (
    ResearchRequest,
    ResearchResponse,
    IngestRequest,
    IngestResponse,
    FactResult,
)
from agents.orchestrator import run_research_pipeline
from tools.rag_tool import ingest_document

router = APIRouter()


@router.post("/research", response_model=ResearchResponse, tags=["Research"])
async def research(request: ResearchRequest):
    """
    Run the full multi-agent research pipeline for a given query.
    """
    logger.info("POST /research query='{}'", request.query)
    try:
        state = run_research_pipeline(request.query)
        facts = [
            FactResult(**f) if isinstance(f, dict) else f
            for f in (state.get("validated_facts") or [])
        ]
        return ResearchResponse(
            query=request.query,
            summary=state.get("summary"),
            validated_facts=facts,
            validation_passed=state.get("validation_passed"),
            final_report=state.get("final_report", ""),
            status=state.get("status", "complete"),
            iterations_used=state.get("iteration", 1),
        )
    except Exception as e:
        logger.exception("Pipeline error for query='{}'", request.query)
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/ingest", response_model=IngestResponse, tags=["Knowledge Base"])
async def ingest(request: IngestRequest):
    """
    Ingest a document into the ChromaDB knowledge base for future RAG retrieval.
    """
    logger.info("POST /ingest source='{}'", request.source)
    success = ingest_document(
        text=request.text, source=request.source, metadata=request.metadata
    )
    return IngestResponse(
        success=success,
        source=request.source,
        message="Document ingested successfully" if success else "Ingestion failed (check ChromaDB connection)",
    )
