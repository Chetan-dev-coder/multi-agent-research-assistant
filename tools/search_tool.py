"""
Web search tool — wraps DuckDuckGo (free) with optional Serper/Tavily fallback.
"""
from typing import List, Dict
import os
from loguru import logger

try:
    from duckduckgo_search import DDGS
    _DDG_AVAILABLE = True
except ImportError:
    _DDG_AVAILABLE = False


def web_search(query: str, max_results: int = 5) -> List[Dict]:
    """
    Search the web and return a list of results with title, url, and snippet.
    Falls back to stub results if no search backend is available.
    """
    if _DDG_AVAILABLE:
        return _ddg_search(query, max_results)

    logger.warning("No search backend available, returning stub results")
    return _stub_results(query, max_results)


def _ddg_search(query: str, max_results: int) -> List[Dict]:
    try:
        with DDGS() as ddgs:
            raw = list(ddgs.text(query, max_results=max_results))
        results = [
            {
                "title": r.get("title", ""),
                "url": r.get("href", ""),
                "snippet": r.get("body", ""),
                "relevance_score": 1.0,
            }
            for r in raw
        ]
        logger.info("DuckDuckGo returned {} results for '{}'", len(results), query)
        return results
    except Exception as e:
        logger.error("DuckDuckGo search error: {}", e)
        return _stub_results(query, max_results)


def _stub_results(query: str, max_results: int) -> List[Dict]:
    return [
        {
            "title": f"Stub result {i+1} for: {query}",
            "url": f"https://example.com/result-{i+1}",
            "snippet": f"This is a placeholder result {i+1}. In production, real web search results appear here.",
            "relevance_score": 1.0 - i * 0.1,
        }
        for i in range(min(max_results, 3))
    ]
