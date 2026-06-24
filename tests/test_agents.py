"""
Unit tests for individual agents.
"""
import pytest
from unittest.mock import patch, MagicMock

from agents.search_agent import SearchAgent
from agents.summarizer_agent import SummarizerAgent
from agents.fact_validator_agent import FactValidatorAgent


MOCK_SEARCH_RESULTS = [
    {
        "title": "Quantum Computing Advances 2024",
        "url": "https://example.com/qc",
        "snippet": "Researchers achieved 1000-qubit processors in 2024.",
        "relevance_score": 0.95,
    }
]


def _mock_claude_response(text: str):
    msg = MagicMock()
    msg.content = [MagicMock(text=text)]
    return msg


class TestSearchAgent:
    @patch("agents.search_agent.anthropic.Anthropic")
    def test_run_returns_list(self, mock_anthropic):
        mock_client = MagicMock()
        mock_anthropic.return_value = mock_client
        mock_client.messages.create.return_value = _mock_claude_response(
            '[{"title": "Test", "url": "https://t.com", "snippet": "Hello", "relevance_score": 0.9}]'
        )
        agent = SearchAgent()
        results = agent.run("quantum computing")
        assert isinstance(results, list)
        assert len(results) == 1
        assert results[0]["title"] == "Test"

    @patch("agents.search_agent.anthropic.Anthropic")
    def test_run_handles_invalid_json(self, mock_anthropic):
        mock_client = MagicMock()
        mock_anthropic.return_value = mock_client
        mock_client.messages.create.return_value = _mock_claude_response("not json at all")
        agent = SearchAgent()
        results = agent.run("test query")
        assert results == []


class TestSummarizerAgent:
    @patch("agents.summarizer_agent.anthropic.Anthropic")
    def test_run_returns_string(self, mock_anthropic):
        mock_client = MagicMock()
        mock_anthropic.return_value = mock_client
        mock_client.messages.create.return_value = _mock_claude_response(
            "## Summary\nQuantum computing made major strides in 2024."
        )
        agent = SummarizerAgent()
        summary = agent.run("quantum computing", MOCK_SEARCH_RESULTS)
        assert isinstance(summary, str)
        assert len(summary) > 0

    @patch("agents.summarizer_agent.anthropic.Anthropic")
    def test_empty_results(self, mock_anthropic):
        agent = SummarizerAgent()
        summary = agent.run("test", [])
        assert "No search results" in summary


class TestFactValidatorAgent:
    @patch("agents.fact_validator_agent.anthropic.Anthropic")
    def test_run_returns_facts_and_bool(self, mock_anthropic):
        mock_client = MagicMock()
        mock_anthropic.return_value = mock_client
        mock_client.messages.create.return_value = _mock_claude_response(
            '[{"claim": "Researchers achieved 1000-qubit processors", "valid": true, "confidence": 0.9, "source": "1"}]'
        )
        agent = FactValidatorAgent()
        facts, passed = agent.run("Summary text", MOCK_SEARCH_RESULTS)
        assert isinstance(facts, list)
        assert isinstance(passed, bool)
        assert facts[0]["valid"] is True
        assert passed is True

    @patch("agents.fact_validator_agent.anthropic.Anthropic")
    def test_empty_summary(self, mock_anthropic):
        agent = FactValidatorAgent()
        facts, passed = agent.run("", [])
        assert facts == []
        assert passed is False
