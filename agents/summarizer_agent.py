"""
Summarizer Agent — condenses raw search results into structured findings.
"""
from typing import List
import anthropic
from loguru import logger

from config import settings


class SummarizerAgent:
    """
    Uses Claude to synthesize multiple search results into a coherent summary.
    """

    def __init__(self):
        self.client = anthropic.Anthropic(api_key=settings.anthropic_api_key)
        self.model = settings.model

    def run(self, query: str, search_results: List[dict]) -> str:
        if not search_results:
            return "No search results available to summarize."

        results_text = "\n\n".join(
            f"[{i+1}] {r.get('title', 'Untitled')}\n"
            f"URL: {r.get('url', 'N/A')}\n"
            f"Snippet: {r.get('snippet', '')}"
            for i, r in enumerate(search_results)
        )

        system = (
            "You are an expert research summarizer. Given a query and search results, "
            "produce a concise, well-structured summary of the key findings. "
            "Use clear headings, highlight the most important points, and cite sources "
            "by number (e.g., [1], [2]). Be factual and objective."
        )
        user_content = (
            f"Research Query: {query}\n\n"
            f"Search Results:\n{results_text}\n\n"
            f"Write a comprehensive summary of the findings."
        )

        logger.debug("SummarizerAgent synthesizing {} results", len(search_results))
        response = self.client.messages.create(
            model=self.model,
            max_tokens=1500,
            system=system,
            messages=[{"role": "user", "content": user_content}],
        )

        summary = response.content[0].text
        logger.info("SummarizerAgent produced summary ({} chars)", len(summary))
        return summary
