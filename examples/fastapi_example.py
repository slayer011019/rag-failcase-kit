"""FastAPI integration example.

Install FastAPI separately to run this file:

    pip install fastapi uvicorn
    uvicorn examples.fastapi_example:app --reload
"""

from fastapi import FastAPI

from rag_failcase_kit import RagLogger


app = FastAPI()
logger = RagLogger(project="fastapi-rag", log_path="logs/fastapi_rag.jsonl")


@app.get("/ask")
def ask(query: str) -> dict:
    """Record one trace around a minimal RAG-like request."""

    with logger.trace(query) as trace:
        documents = [{"content": "FastAPI is a Python web framework.", "score": 0.88}]
        trace.log_retrieval(documents, top_k=1)

        if not documents:
            trace.log_fallback("no_context", reason="Retriever returned no documents.")
            answer = "I do not have enough context to answer."
        else:
            answer = "FastAPI is commonly used to build Python APIs."

        trace.log_answer(answer)
        return {"answer": answer, "trace_id": trace.trace_id}
