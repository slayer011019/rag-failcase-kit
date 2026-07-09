"""LangGraph-style integration example without importing LangGraph.

The package does not depend on LangGraph. This example shows where tracing can
be placed inside graph node functions.
"""

from typing import Dict, List, TypedDict

from rag_failcase_kit import RagLogger


class State(TypedDict, total=False):
    query: str
    documents: List[Dict[str, object]]
    answer: str
    trace_id: str


logger = RagLogger(project="langgraph-rag", log_path="logs/langgraph_rag.jsonl")


def rag_node(state: State) -> State:
    """Example node that records retrieval and answer generation."""

    query = state["query"]
    with logger.trace(query) as trace:
        documents = [{"content": "Graph nodes can share state.", "score": 0.83}]
        trace.log_retrieval(documents, top_k=2)

        answer = "A graph node can log retrieval and answer events inside one trace."
        trace.log_answer(answer)

        return {
            **state,
            "documents": documents,
            "answer": answer,
            "trace_id": trace.trace_id,
        }
