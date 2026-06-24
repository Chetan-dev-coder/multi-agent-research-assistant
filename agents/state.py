"""
Shared state schema for the LangGraph multi-agent pipeline.
"""
from typing import Annotated, List, Optional, TypedDict
import operator


class ResearchState(TypedDict, total=False):
    """Typed state passed between agents in the LangGraph pipeline."""
    query: str
    search_results: Annotated[List[dict], operator.add]
    summary: Optional[str]
    validated_facts: Annotated[List[dict], operator.add]
    validation_passed: Optional[bool]
    rag_context: Optional[str]
    final_report: Optional[str]
    iteration: int
    error: Optional[str]
    status: str
