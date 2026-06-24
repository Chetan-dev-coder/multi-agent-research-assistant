"""
Pydantic models for API request/response validation.
"""
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field


class ResearchRequest(BaseModel):
    query: str = Field(..., min_length=3, max_length=500, description="Research query")
    max_iterations: int = Field(2, ge=1, le=5, description="Max validation retry loops")

    model_config = {"json_schema_extra": {"example": {"query": "Latest advances in quantum computing 2024"}}}


class FactResult(BaseModel):
    claim: str
    valid: bool
    confidence: float
    source: Optional[str] = None


class ResearchResponse(BaseModel):
    query: str
    summary: Optional[str]
    validated_facts: List[FactResult] = []
    validation_passed: Optional[bool]
    final_report: str
    status: str
    iterations_used: int


class IngestRequest(BaseModel):
    text: str = Field(..., min_length=10)
    source: str = Field(..., description="Document identifier / URL")
    metadata: Dict[str, Any] = Field(default_factory=dict)


class IngestResponse(BaseModel):
    success: bool
    source: str
    message: str


class HealthResponse(BaseModel):
    status: str
    version: str
