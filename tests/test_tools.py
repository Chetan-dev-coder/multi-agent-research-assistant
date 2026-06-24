"""
Unit tests for tool wrappers.
"""
import pytest
from tools.mcp_contracts import (
    MCPRequest,
    MCPResponse,
    ToolName,
    make_search_request,
    make_rag_request,
)
from tools.search_tool import _stub_results


class TestMCPContracts:
    def test_make_search_request(self):
        req = make_search_request("AI safety", max_results=3)
        assert req.tool == ToolName.WEB_SEARCH
        assert req.parameters["query"] == "AI safety"
        assert req.parameters["max_results"] == 3

    def test_make_rag_request(self):
        req = make_rag_request("neural networks", n_results=4)
        assert req.tool == ToolName.RAG_RETRIEVE
        assert req.parameters["query"] == "neural networks"

    def test_mcp_response_defaults(self):
        resp = MCPResponse(tool="web_search", data={"results": []})
        assert resp.success is True
        assert resp.error is None


class TestSearchTool:
    def test_stub_results_returns_list(self):
        results = _stub_results("test query", max_results=3)
        assert isinstance(results, list)
        assert len(results) == 3

    def test_stub_results_structure(self):
        results = _stub_results("AI", max_results=1)
        assert "title" in results[0]
        assert "url" in results[0]
        assert "snippet" in results[0]
        assert "relevance_score" in results[0]
