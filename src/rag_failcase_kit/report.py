"""Read and summarize JSONL trace logs."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Union


def load_records(log_path: Union[str, Path]) -> List[Dict[str, Any]]:
    """Load trace records from a JSONL file."""

    path = Path(log_path)
    if not path.exists():
        raise FileNotFoundError(f"Log file not found: {path}")

    records: List[Dict[str, Any]] = []
    with path.open("r", encoding="utf-8") as file:
        for line in file:
            if line.strip():
                records.append(json.loads(line))
    return records


def summarize(records: Iterable[Dict[str, Any]]) -> Dict[str, Any]:
    """Return aggregate statistics for trace records."""

    items = list(records)
    total = len(items)
    failures = [record for record in items if record.get("status") != "success"]
    fallback_used = [record for record in items if record.get("fallback", {}).get("used")]
    latencies = [
        record["latency_ms"]
        for record in items
        if isinstance(record.get("latency_ms"), (int, float))
    ]

    return {
        "total_traces": total,
        "successes": total - len(failures),
        "failures": len(failures),
        "fallback_used": len(fallback_used),
        "avg_latency_ms": round(sum(latencies) / len(latencies), 3) if latencies else None,
    }


def failure_records(records: Iterable[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Return records that indicate a failed or errored trace."""

    return [record for record in records if record.get("status") != "success"]


def find_record(records: Iterable[Dict[str, Any]], trace_id: str) -> Optional[Dict[str, Any]]:
    """Find a trace by ID."""

    for record in records:
        if record.get("trace_id") == trace_id:
            return record
    return None
