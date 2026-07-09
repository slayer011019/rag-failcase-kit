"""Schema helpers for trace records.

The project intentionally uses plain dictionaries instead of a validation
dependency. This keeps the MVP lightweight and easy to inspect.
"""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Dict, List, Optional


TraceRecord = Dict[str, Any]
DocumentRecord = Dict[str, Any]


def utc_now_iso() -> str:
    """Return the current UTC time as an ISO-8601 string."""

    return datetime.now(timezone.utc).isoformat()


def new_trace_record(
    *,
    trace_id: str,
    project: str,
    query: str,
    created_at: Optional[str] = None,
) -> TraceRecord:
    """Create the default JSON-serializable record for one RAG trace."""

    return {
        "trace_id": trace_id,
        "project": project,
        "query": query,
        "retrieval": {
            "documents": [],
            "top_k": None,
            "min_score": None,
        },
        "retrieved_count": 0,
        "fallback": {
            "used": False,
            "strategy": None,
            "reason": None,
        },
        "answer": None,
        "answer_preview": None,
        "latency_ms": None,
        "status": "running",
        "error": None,
        "created_at": created_at or utc_now_iso(),
    }


def preview_text(value: Any, *, limit: int = 500) -> Optional[str]:
    """Convert a value to a bounded text preview."""

    if value is None:
        return None

    text = str(value)
    if len(text) <= limit:
        return text
    return text[:limit] + "..."


def extract_documents(documents: List[Any], *, content_limit: int = 500) -> List[DocumentRecord]:
    """Normalize dictionaries or document-like objects into safe log records.

    Supported object attributes are intentionally broad enough for common RAG
    libraries without importing them: page_content, metadata, source, and score.
    """

    return [extract_document(document, content_limit=content_limit) for document in documents]


def extract_document(document: Any, *, content_limit: int = 500) -> DocumentRecord:
    """Normalize one document-like value into a JSON-serializable dictionary."""

    if isinstance(document, dict):
        content = (
            document.get("content")
            or document.get("page_content")
            or document.get("text")
            or document.get("body")
        )
        metadata = document.get("metadata") or {}
        source = document.get("source")
        if source is None and isinstance(metadata, dict):
            source = metadata.get("source")
        score = document.get("score")
        if score is None:
            score = document.get("similarity_score")
    else:
        content = getattr(document, "page_content", None) or getattr(document, "content", None)
        metadata = getattr(document, "metadata", {}) or {}
        source = getattr(document, "source", None)
        if source is None and isinstance(metadata, dict):
            source = metadata.get("source")
        score = getattr(document, "score", None)

    return {
        "content_preview": preview_text(content, limit=content_limit),
        "metadata": make_json_safe(metadata),
        "source": source,
        "score": score,
    }


def make_json_safe(value: Any) -> Any:
    """Convert common Python values into JSON-safe structures."""

    if value is None or isinstance(value, (str, int, float, bool)):
        return value
    if isinstance(value, dict):
        return {str(key): make_json_safe(item) for key, item in value.items()}
    if isinstance(value, (list, tuple, set)):
        return [make_json_safe(item) for item in value]
    return str(value)
