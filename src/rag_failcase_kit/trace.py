"""Trace object used to record one RAG execution."""

from __future__ import annotations

import traceback
from time import perf_counter
from typing import Any, List, Optional
from uuid import uuid4

from rag_failcase_kit.schema import extract_documents, new_trace_record, preview_text
from rag_failcase_kit.writer import JsonlWriter


class RagTrace:
    """Collect structured events for one RAG pipeline run."""

    def __init__(self, *, project: str, query: str, writer: JsonlWriter) -> None:
        self.project = project
        self.query = query
        self.writer = writer
        self.trace_id = str(uuid4())
        self.record = new_trace_record(
            trace_id=self.trace_id,
            project=self.project,
            query=self.query,
        )
        self._started_at = perf_counter()
        self._finished = False

    def __enter__(self) -> "RagTrace":
        """Enter the trace context manager."""

        return self

    def __exit__(self, exc_type: Any, exc: Any, tb: Any) -> bool:
        """Finish the trace when leaving a context manager.

        Exceptions are logged and then allowed to propagate.
        """

        if exc is not None:
            self.log_error(exc)
            self.finish(status="error")
            return False

        if not self._finished:
            self.finish()
        return False

    def log_retrieval(
        self,
        documents: List[Any],
        top_k: Optional[int] = None,
        min_score: Optional[float] = None,
    ) -> None:
        """Log retrieved documents and retrieval parameters."""

        normalized_documents = extract_documents(documents)
        self.record["retrieval"] = {
            "documents": normalized_documents,
            "top_k": top_k,
            "min_score": min_score,
        }
        self.record["retrieved_count"] = len(normalized_documents)

    def log_fallback(self, strategy: str, reason: Optional[str] = None) -> None:
        """Log that fallback behavior was used."""

        self.record["fallback"] = {
            "used": True,
            "strategy": strategy,
            "reason": reason,
        }

    def log_answer(self, answer: Any) -> None:
        """Log the generated answer and a bounded preview."""

        self.record["answer"] = answer
        self.record["answer_preview"] = preview_text(answer)

    def log_error(self, error: Any) -> None:
        """Log an error raised or observed during the RAG run."""

        if isinstance(error, BaseException):
            formatted_traceback = None
            if error.__traceback__ is not None:
                formatted_traceback = "".join(
                    traceback.format_exception(type(error), error, error.__traceback__)
                )
            self.record["error"] = {
                "type": error.__class__.__name__,
                "message": str(error),
                "traceback": formatted_traceback,
            }
        else:
            self.record["error"] = {
                "type": type(error).__name__,
                "message": str(error),
                "traceback": None,
            }

    def finish(self, status: str = "success") -> None:
        """Finalize and write the trace exactly once."""

        if self._finished:
            return

        elapsed_ms = (perf_counter() - self._started_at) * 1000
        self.record["latency_ms"] = round(elapsed_ms, 3)
        self.record["status"] = status
        self.writer.write(self.record)
        self._finished = True
