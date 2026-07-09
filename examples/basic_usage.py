"""Basic usage example for rag-failcase-kit."""

from rag_failcase_kit import RagLogger


logger = RagLogger(project="demo-rag", log_path="logs/rag_traces.jsonl")

with logger.trace("What is RAG?") as trace:
    trace.log_retrieval(
        [
            {
                "content": "Retrieval-augmented generation combines retrieval with text generation.",
                "source": "docs/rag.md",
                "score": 0.91,
            }
        ],
        top_k=3,
        min_score=0.7,
    )
    trace.log_answer("RAG retrieves relevant context and uses it to generate an answer.")
