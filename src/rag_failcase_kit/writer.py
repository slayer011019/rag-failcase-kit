"""JSONL writer for trace records."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, Union


class JsonlWriter:
    """Append JSON records to a JSONL file."""

    def __init__(self, log_path: Union[str, Path]) -> None:
        self.log_path = Path(log_path)
        self.log_path.parent.mkdir(parents=True, exist_ok=True)

    def write(self, record: Dict[str, Any]) -> None:
        """Append one JSON-serializable record as a single line."""

        with self.log_path.open("a", encoding="utf-8") as file:
            json.dump(record, file, ensure_ascii=False, default=str)
            file.write("\n")
