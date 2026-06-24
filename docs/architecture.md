# Architecture Deep Dive

## LangGraph State Graph

The pipeline is built as a directed acyclic graph (with one conditional back-edge for retry):

```
Entry ──▶ RAG ──▶ Search ──▶ Summarizer ──▶ Validator ──▶ [conditional]
                   ▲                                            │
                   │              fail (iteration < 2)         │
                   └────────────────────────────────────────────┘
                                                                │ pass
                                                           Report ──▶ END
```

### State schema (`agents/state.py`)

`ResearchState` is a Pydantic model annotated with `operator.add` for list fields — LangGraph merges appended values automatically across nodes.

## MCP Tool Contracts

Each tool invocation follows the MCP request/response pattern:

1. Caller constructs an `MCPRequest` with a `ToolName` enum and typed `parameters`
2. Tool validates params against its `*Parameters` model
3. Tool returns an `MCPResponse` with `success`, `data`, and optional `error`

This guarantees schema-reliable communication between agents and services, regardless of which agent is invoking which tool.

## RAG Pipeline

```
Ingest path:   text ──▶ paragraph chunking ──▶ sentence-transformer embeddings ──▶ ChromaDB
Retrieve path: query ──▶ embed query ──▶ cosine similarity search ──▶ top-k context string
```

The RAG context is injected into the Search Agent's prompt, grounding web searches with existing knowledge base content.

## Fact Validation & Retry Logic

The `FactValidatorAgent` extracts discrete factual claims from the summary and cross-checks each against source snippets. If fewer than 80% of claims validate, LangGraph routes back to the Search node for a fresh retrieval pass (max 2 retries).
