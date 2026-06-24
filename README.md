# 🤖 Multi-Agent Research Assistant

A production-ready **multi-agent AI system** built with LangGraph, Anthropic Claude, and ChromaDB — orchestrating specialized agents for web search, summarization, and fact validation in a coordinated pipeline.

![Python](https://img.shields.io/badge/Python-3.11+-blue?logo=python)
![FastAPI](https://img.shields.io/badge/FastAPI-0.111+-green?logo=fastapi)
![LangGraph](https://img.shields.io/badge/LangGraph-0.1+-orange)
![Claude](https://img.shields.io/badge/Anthropic-Claude_3.5-purple?logo=anthropic)
![Docker](https://img.shields.io/badge/Docker-ready-blue?logo=docker)
![License](https://img.shields.io/badge/License-MIT-lightgrey)

---

## 📐 Architecture

```
User Query
    │
    ▼
┌─────────────────────────────────────────────────────┐
│                  LangGraph Pipeline                  │
│                                                     │
│  ┌─────────┐   ┌─────────┐   ┌───────────────────┐ │
│  │   RAG   │──▶│ Search  │──▶│   Summarizer      │ │
│  │  Node   │   │  Agent  │   │     Agent         │ │
│  └─────────┘   └─────────┘   └───────────────────┘ │
│  ChromaDB        Claude          Claude             │
│  Vector Search   Tool Use        Synthesis          │
│                                        │            │
│                              ┌─────────▼─────────┐  │
│                              │  Fact Validator   │  │
│                              │     Agent         │  │
│                              └─────────┬─────────┘  │
│                                        │            │
│                              ┌─────────▼─────────┐  │
│                        ┌─────┤ Conditional Edge  │  │
│                        │     └───────────────────┘  │
│                 fail / retry            │ pass       │
│                        │         ┌─────▼──────┐     │
│                        └────────▶│   Report   │     │
│                                  │    Node    │     │
│                                  └────────────┘     │
└─────────────────────────────────────────────────────┘
    │
    ▼
FastAPI REST API  /  CLI
```

### Agent Responsibilities

| Agent | Role | Model |
|-------|------|-------|
| **Search Agent** | Generates sub-queries, retrieves web results | Claude 3.5 Sonnet |
| **Summarizer Agent** | Synthesizes findings into structured summary | Claude 3.5 Sonnet |
| **Fact Validator Agent** | Cross-checks claims, returns pass/fail | Claude 3.5 Sonnet |

---

## 🛠️ Tech Stack

`Python` · `LangGraph` · `Anthropic Claude API` · `MCP` · `FastAPI` · `Pydantic` · `ChromaDB` · `Docker` · `GitHub Actions` · `Pytest`

---

## 🚀 Quick Start

### 1. Clone & configure

```bash
git clone https://github.com/<your-username>/multi-agent-research-assistant.git
cd multi-agent-research-assistant

cp .env.example .env
# Edit .env and add your ANTHROPIC_API_KEY
```

### 2. Install dependencies

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### 3. Run via CLI

```bash
python main.py "What are the latest advances in quantum computing?"
```

### 4. Run via API

```bash
uvicorn api.main:app --reload --port 8080
```

Then open [http://localhost:8080/docs](http://localhost:8080/docs) for the interactive Swagger UI.

**Example request:**

```bash
curl -X POST http://localhost:8080/api/v1/research \
  -H "Content-Type: application/json" \
  -d '{"query": "Latest advances in quantum computing 2024"}'
```

---

## 🐳 Docker

### Using Docker Compose (recommended)

Spins up the API + ChromaDB together:

```bash
docker compose up --build
```

### Manual Docker build

```bash
docker build -t research-assistant .
docker run -p 8080:8080 --env-file .env research-assistant
```

---

## 📡 API Reference

### `POST /api/v1/research`

Run the full multi-agent pipeline for a query.

**Request body:**
```json
{
  "query": "string (3–500 chars)",
  "max_iterations": 2
}
```

**Response:**
```json
{
  "query": "...",
  "summary": "## Summary\n...",
  "validated_facts": [
    { "claim": "...", "valid": true, "confidence": 0.92, "source": "1" }
  ],
  "validation_passed": true,
  "final_report": "# Research Report\n...",
  "status": "complete",
  "iterations_used": 1
}
```

### `POST /api/v1/ingest`

Ingest a document into the ChromaDB knowledge base.

```json
{
  "text": "Document content...",
  "source": "https://example.com/paper",
  "metadata": {}
}
```

### `GET /health`

Returns `{ "status": "ok", "version": "1.0.0" }`.

---

## 🧠 Key Features

### LangGraph State Graph
- Typed `ResearchState` shared across all nodes
- Conditional edges: automatically retries search if fact validation fails (up to 2x)
- Clean separation between nodes — each agent is independently testable

### Model Context Protocol (MCP)
- `MCPRequest` / `MCPResponse` Pydantic contracts for every tool call
- Structured input validation via `SearchParameters`, `RAGRetrieveParameters`, etc.
- Enables reliable agent-to-service communication with schema guarantees

### RAG Pipeline
- ChromaDB vector store with `sentence-transformers` embeddings (`all-MiniLM-L6-v2`)
- Paragraph-level chunking on ingest
- Context injected into search agent for grounded retrieval

### Anthropic Claude Integration
- All agents use `claude-3-5-sonnet-20241022` as the reasoning core
- Pydantic-validated structured outputs (JSON) with regex fence stripping
- Schema-reliable responses across all agent interactions

---

## 🧪 Tests

```bash
pytest
```

Runs all unit and integration tests with coverage:

```
tests/
├── test_agents.py     # SearchAgent, SummarizerAgent, FactValidatorAgent
├── test_api.py        # FastAPI endpoint tests with mocked pipeline
└── test_tools.py      # MCP contracts, search tool stubs
```

---

## 📁 Project Structure

```
multi-agent-research-assistant/
├── agents/
│   ├── __init__.py
│   ├── orchestrator.py        # LangGraph state graph + conditional edges
│   ├── state.py               # Shared ResearchState schema
│   ├── search_agent.py        # Web search via Claude
│   ├── summarizer_agent.py    # Result synthesis via Claude
│   └── fact_validator_agent.py # Fact-checking via Claude
├── tools/
│   ├── __init__.py
│   ├── mcp_contracts.py       # MCP Pydantic tool contracts
│   ├── rag_tool.py            # ChromaDB ingest & retrieval
│   └── search_tool.py        # DuckDuckGo / stub search backend
├── api/
│   ├── __init__.py
│   ├── main.py                # FastAPI app + lifespan
│   ├── routes.py              # /research and /ingest endpoints
│   └── models.py              # Request / response Pydantic models
├── tests/
│   ├── test_agents.py
│   ├── test_api.py
│   └── test_tools.py
├── .github/
│   └── workflows/
│       └── ci.yml             # CI test + Docker build/push
├── config.py                  # pydantic-settings config
├── main.py                    # CLI entry point
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
├── pytest.ini
├── .env.example
└── .gitignore
```

---

## ⚙️ Configuration

All configuration is via environment variables (see `.env.example`):

| Variable | Default | Description |
|----------|---------|-------------|
| `ANTHROPIC_API_KEY` | **required** | Your Anthropic API key |
| `APP_ENV` | `development` | `development` or `production` |
| `MAX_ITERATIONS` | `10` | Max pipeline retries |
| `CHROMA_HOST` | `localhost` | ChromaDB host |
| `CHROMA_PORT` | `8000` | ChromaDB port |
| `API_HOST` | `0.0.0.0` | FastAPI bind host |
| `API_PORT` | `8080` | FastAPI bind port |

---

## 🔐 GitHub Actions Secrets

For CI/CD to work, add these secrets in your GitHub repo settings:

| Secret | Description |
|--------|-------------|
| `ANTHROPIC_API_KEY` | Your Anthropic API key (for test runs) |
| `DOCKERHUB_USERNAME` | Docker Hub username (for image push) |
| `DOCKERHUB_TOKEN` | Docker Hub access token |

---

## 📄 License

MIT — see [LICENSE](LICENSE) for details.
