"""
CLI entry point — run a research query directly from the terminal.

Usage:
    python main.py "What are the latest advances in quantum computing?"
"""
import sys
from loguru import logger
from agents.orchestrator import run_research_pipeline


def main():
    if len(sys.argv) < 2:
        print("Usage: python main.py \"<your research query>\"")
        sys.exit(1)

    query = " ".join(sys.argv[1:])
    print(f"\n🔍 Running research pipeline for: {query}\n")

    state = run_research_pipeline(query)

    print("=" * 60)
    print(state.get("final_report", "No report generated."))
    print("=" * 60)

    facts = state.get("validated_facts", [])
    passed = state.get("validation_passed")
    print(f"\n✅ Validation: {'PASSED' if passed else 'FAILED'} ({len(facts)} facts checked)")


if __name__ == "__main__":
    main()
