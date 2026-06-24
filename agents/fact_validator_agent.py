"""
Fact Validator Agent — cross-checks claims in the summary against source results.
"""
from typing import List, Tuple
import json
import re
import anthropic
from loguru import logger

from config import settings


class FactValidatorAgent:
    """
    Uses Claude to extract factual claims from the summary and verify each
    against the raw search result snippets.
    """

    def __init__(self):
        self.client = anthropic.Anthropic(api_key=settings.anthropic_api_key)
        self.model = settings.model

    def run(
        self, summary: str, search_results: List[dict]
    ) -> Tuple[List[dict], bool]:
        """
        Returns:
            facts: list of {claim, valid, confidence, source}
            passed: True if ≥ 80% of claims validated
        """
        if not summary:
            return [], False

        sources_text = "\n".join(
            f"[{i+1}] {r.get('snippet', '')}" for i, r in enumerate(search_results)
        )

        system = (
            "You are a rigorous fact-checker. Extract the key factual claims from the "
            "summary, then verify each against the provided sources. "
            "Return ONLY a JSON array where each element has: "
            "claim (string), valid (bool), confidence (0.0-1.0), source (source number or null). "
            "No markdown, no extra text."
        )
        user_content = (
            f"Summary to fact-check:\n{summary}\n\n"
            f"Sources:\n{sources_text}"
        )

        logger.debug("FactValidatorAgent checking claims")
        response = self.client.messages.create(
            model=self.model,
            max_tokens=1500,
            system=system,
            messages=[{"role": "user", "content": user_content}],
        )

        raw = response.content[0].text
        clean = re.sub(r"```(?:json)?|```", "", raw).strip()

        try:
            facts = json.loads(clean)
            if not isinstance(facts, list):
                facts = [facts]
        except json.JSONDecodeError:
            logger.error("FactValidatorAgent: failed to parse JSON")
            facts = []

        valid_count = sum(1 for f in facts if f.get("valid", False))
        passed = (valid_count / len(facts) >= 0.8) if facts else False

        logger.info(
            "FactValidatorAgent: {}/{} claims valid, passed={}",
            valid_count, len(facts), passed,
        )
        return facts, passed
