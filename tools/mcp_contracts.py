"""
Model Context Protocol (MCP) tool wrapper contracts.
Defines structured input/output schemas for reliable agent-to-service communication.
"""
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field
from enum import Enum


class ToolName(str, Enum):
    WEB_SEARCH = "web_search"
    RAG_RETRIEVE = "rag_retrieve"
    RAG_INGEST = "rag_ingest"
    SUMMARIZE = "summarize"
    FACT_CHECK = "fact_check"


class MCPRequest(BaseModel):
    """Standardised MCP tool invocation request."""

    tool: ToolName = Field(..., description="Name of the tool to invoke")
    parameters: Dict[str, Any] = Field(
        default_factory=dict, description="Tool-specific parameters"
    )
    request_id: Optional[str] = Field(None, description="Idempotency key")
    metadata: Dict[str, Any] = Field(default_factory=dict)

    class Config:
        use_enum_values = True


class MCPResponse(BaseModel):
    """Standardised MCP tool response."""

    tool: str
    request_id: Optional[str] = None
    success: bool = True
    data: Any = None
    error: Optional[str] = None
    metadata: Dict[str, Any] = Field(default_factory=dict)


class SearchParameters(BaseModel):
    query: str
    max_results: int = Field(5, ge=1, le=20)
    language: str = "en"


class RAGRetrieveParameters(BaseModel):
    query: str
    n_results: int = Field(5, ge=1, le=50)
    collection: Optional[str] = None


class RAGIngestParameters(BaseModel):
    text: str
    source: str
    metadata: Dict[str, Any] = Field(default_factory=dict)


def make_search_request(query: str, max_results: int = 5) -> MCPRequest:
    params = SearchParameters(query=query, max_results=max_results)
    return MCPRequest(tool=ToolName.WEB_SEARCH, parameters=params.model_dump())


def make_rag_request(query: str, n_results: int = 5) -> MCPRequest:
    params = RAGRetrieveParameters(query=query, n_results=n_results)
    return MCPRequest(tool=ToolName.RAG_RETRIEVE, parameters=params.model_dump())
