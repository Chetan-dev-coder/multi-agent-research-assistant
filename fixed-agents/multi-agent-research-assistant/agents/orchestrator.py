"""
LangGraph orchestrator — wires agents together with state graphs and conditional edges.
"""
from langgraph.graph import StateGraph, END
from loguru import logger

from .state import ResearchState
from .search_agent import SearchAgent
from .summarizer_agent import SummarizerAgent
from .fact_validator_agent import FactValidatorAgent
from tools.rag_tool import retrieve_context


def rag_node(state: ResearchState) -> dict:
    logger.info("RAG node: retrieving context for query='{}'", state["query"])
    context = retrieve_context(state["query"])
    return {"rag_context": context, "status": "rag_done"}


def search_node(state: ResearchState) -> dict:
    logger.info("Search node: running web search")
    agent = SearchAgent()
    results = agent.run(state["query"], context=state.get("rag_context"))
    return {"search_results": results, "status": "search_done"}


def summarizer_node(state: ResearchState) -> dict:
    results = state.get("search_results", [])
    logger.info("Summarizer node: condensing {} results", len(results))
    agent = SummarizerAgent()
    summary = agent.run(state["query"], results)
    return {"summary": summary, "status": "summarized"}


def validator_node(state: ResearchState) -> dict:
    logger.info("Validator node: fact-checking summary")
    agent = FactValidatorAgent()
    facts, passed = agent.run(state.get("summary", ""), state.get("search_results", []))
    return {
        "validated_facts": facts,
        "validation_passed": passed,
        "status": "validated",
    }


def report_node(state: ResearchState) -> dict:
    logger.info("Report node: generating final report")
    facts = state.get("validated_facts", [])
    facts_text = "\n".join(
        f"- {'✓' if f.get('valid') else '✗'} {f.get('claim', '')}" for f in facts
    )
    report = (
        f"# Research Report\n\n"
        f"**Query:** {state['query']}\n\n"
        f"## Summary\n{state.get('summary', 'N/A')}\n\n"
        f"## Validated Facts\n{facts_text}\n"
    )
    return {"final_report": report, "status": "complete"}


def should_retry(state: ResearchState) -> str:
    if state.get("validation_passed"):
        return "report"
    iteration = state.get("iteration", 0)
    if iteration >= 2:
        logger.warning("Max iterations reached, proceeding to report anyway")
        return "report"
    logger.info("Validation failed — retrying search (iteration {})", iteration + 1)
    return "search"


def build_graph() -> StateGraph:
    graph = StateGraph(ResearchState)

    graph.add_node("rag", rag_node)
    graph.add_node("search", search_node)
    graph.add_node("summarizer", summarizer_node)
    graph.add_node("validator", validator_node)
    graph.add_node("report", report_node)

    graph.set_entry_point("rag")
    graph.add_edge("rag", "search")
    graph.add_edge("search", "summarizer")
    graph.add_edge("summarizer", "validator")
    graph.add_conditional_edges(
        "validator",
        should_retry,
        {"search": "search", "report": "report"},
    )
    graph.add_edge("report", END)

    return graph.compile()


_graph = None


def run_research_pipeline(query: str) -> dict:
    global _graph
    if _graph is None:
        _graph = build_graph()

    initial_state: ResearchState = {
        "query": query,
        "search_results": [],
        "validated_facts": [],
        "iteration": 0,
        "status": "pending",
    }
    result = _graph.invoke(initial_state)
    return result
