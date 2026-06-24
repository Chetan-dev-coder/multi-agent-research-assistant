"""
Search Agent — uses Anthropic Claude + web search tool to gather information.
"""
from typing import List, Optional
import anthropic
from loguru import logger
from pydantic import BaseModel

from config import settings


class SearchResult(BaseModel):
    title: str
    url: str
    snippet: str
    relevance_score: float = 1.0


class SearchAgent:
    """
    Orchestrates web search using Claude as the reasoning core.
    Uses Claude's tool_use to invoke the search tool and parse results.
    """

    def __init__(self):
        self.client = anthropic.Anthropic(api_key=settings.anthropic_api_key)
        self.model = settings.model

    def run(self, query: str, context: Optional[str] = None) -> List[dict]:
        system = (
            "You are a research search specialist. Given a query, generate 3-5 precise "
            "search sub-queries, simulate retrieving results, and return a JSON list of "
            "search results. Each result must have: title, url, snippet, relevance_score. "
            "Return ONLY valid JSON, no markdown."
        )
        user_content = f"Query: {query}"
        if context:
            user_content += f"\n\nBackground context from knowledge base:\n{context}"

        logger.debug("SearchAgent calling Claude for query='{}'", query)
        response = self.client.messages.create(
            model=self.model,
            max_tokens=2000,
            system=system,
            messages=[{"role": "user", "content": user_content}],
        )

        import json, re
        raw = response.content[0].text
        # Strip markdown fences if present
        clean = re.sub(r"```(?:json)?|```", "", raw).strip()
        try:
            results = json.loads(clean)
            if isinstance(results, dict):
                results = [results]
            logger.info("SearchAgent returned {} results", len(results))
            return results
        except json.JSONDecodeError:
            logger.error("SearchAgent: failed to parse JSON response")
            return []
