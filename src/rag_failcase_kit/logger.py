"""Public logger facade for creating RAG traces."""

from __future__ import annotations

from pathlib import Path
from typing import Union

from rag_failcase_kit.trace import RagTrace
from rag_failcase_kit.writer import JsonlWriter


class RagLogger:
    """Create structured JSONL traces for RAG runs.

    Args:
        project: Human-readable project or application name.
        log_path: JSONL file path where traces will be appended.
    """

    def __init__(self, project: str, log_path: Union[str, Path] = "logs/rag_traces.jsonl") -> None:
        self.project = project
        self.log_path = Path(log_path)
        self.writer = JsonlWriter(self.log_path)

    def trace(self, query: str) -> RagTrace:
        """Create a context manager for one RAG query execution."""

        return RagTrace(project=self.project, query=query, writer=self.writer)
