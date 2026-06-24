"""
Integration tests for the FastAPI endpoints.
"""
import pytest
from unittest.mock import patch, MagicMock
from fastapi.testclient import TestClient

from api.main import app

client = TestClient(app)


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"


@patch("api.routes.run_research_pipeline")
def test_research_endpoint(mock_pipeline):
    mock_pipeline.return_value = {
        "query": "quantum computing",
        "summary": "Quantum computing is advancing rapidly.",
        "validated_facts": [
            {"claim": "Qubits improve year over year", "valid": True, "confidence": 0.9, "source": "1"}
        ],
        "validation_passed": True,
        "final_report": "# Report\nQuantum computing is advancing rapidly.",
        "status": "complete",
        "iteration": 1,
    }
    response = client.post("/api/v1/research", json={"query": "quantum computing"})
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "complete"
    assert data["validation_passed"] is True


def test_research_missing_query():
    response = client.post("/api/v1/research", json={})
    assert response.status_code == 422


@patch("api.routes.ingest_document")
def test_ingest_endpoint(mock_ingest):
    mock_ingest.return_value = True
    response = client.post(
        "/api/v1/ingest",
        json={"text": "ChromaDB is an open-source vector database.", "source": "test-doc"},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
