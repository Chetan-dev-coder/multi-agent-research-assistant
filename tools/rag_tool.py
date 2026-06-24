"""
RAG pipeline using ChromaDB for vector search and semantic knowledge retrieval.
"""
from typing import List, Optional
from loguru import logger

try:
    import chromadb
    from chromadb.utils import embedding_functions
    _CHROMA_AVAILABLE = True
except ImportError:
    _CHROMA_AVAILABLE = False
    logger.warning("chromadb not installed — RAG tool running in stub mode")

from config import settings


def _get_client():
    """Return a ChromaDB HTTP client."""
    if not _CHROMA_AVAILABLE:
        return None
    return chromadb.HttpClient(
        host=settings.chroma_host,
        port=settings.chroma_port,
    )


def _get_collection(client):
    ef = embedding_functions.SentenceTransformerEmbeddingFunction(
        model_name="all-MiniLM-L6-v2"
    )
    return client.get_or_create_collection(
        name=settings.chroma_collection,
        embedding_function=ef,
    )


def retrieve_context(query: str, n_results: int = 5) -> Optional[str]:
    """
    Retrieve semantically similar documents from ChromaDB for the given query.
    Returns a concatenated context string, or None if ChromaDB is unavailable.
    """
    if not _CHROMA_AVAILABLE:
        logger.debug("RAG stub: returning None for query='{}'", query)
        return None

    try:
        client = _get_client()
        collection = _get_collection(client)
        results = collection.query(query_texts=[query], n_results=n_results)
        documents = results.get("documents", [[]])[0]
        if not documents:
            return None
        context = "\n\n---\n\n".join(documents)
        logger.info("RAG retrieved {} chunks for query='{}'", len(documents), query)
        return context
    except Exception as e:
        logger.error("RAG retrieve error: {}", e)
        return None


def ingest_document(text: str, source: str, metadata: Optional[dict] = None) -> bool:
    """
    Ingest a document into the ChromaDB knowledge base.
    Chunks text into paragraphs and embeds each chunk.
    """
    if not _CHROMA_AVAILABLE:
        logger.warning("RAG stub: ingest skipped (chromadb not available)")
        return False

    try:
        client = _get_client()
        collection = _get_collection(client)

        # Simple paragraph chunking
        chunks = [c.strip() for c in text.split("\n\n") if c.strip()]
        ids = [f"{source}_{i}" for i in range(len(chunks))]
        metas = [{**(metadata or {}), "source": source, "chunk": i} for i in range(len(chunks))]

        collection.add(documents=chunks, ids=ids, metadatas=metas)
        logger.info("RAG ingested {} chunks from source='{}'", len(chunks), source)
        return True
    except Exception as e:
        logger.error("RAG ingest error: {}", e)
        return False
