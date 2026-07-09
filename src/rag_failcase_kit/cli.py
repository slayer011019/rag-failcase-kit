"""Command line interface for rag-failcase-kit."""

from __future__ import annotations

import argparse
import json
import sys
from typing import Any, Dict, List, Optional, Union

from rag_failcase_kit.report import failure_records, find_record, load_records, summarize


def build_parser() -> argparse.ArgumentParser:
    """Build the CLI argument parser."""

    parser = argparse.ArgumentParser(
        prog="rag-failcase",
        description="Inspect rag-failcase-kit JSONL trace logs.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    summary_parser = subparsers.add_parser("summary", help="Show aggregate log statistics.")
    summary_parser.add_argument("log_path")

    failures_parser = subparsers.add_parser("failures", help="List failed traces.")
    failures_parser.add_argument("log_path")

    inspect_parser = subparsers.add_parser("inspect", help="Show one trace by ID.")
    inspect_parser.add_argument("log_path")
    inspect_parser.add_argument("--trace-id", required=True)

    return parser


def main(argv: Optional[List[str]] = None) -> int:
    """Run the command line interface."""

    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        records = load_records(args.log_path)
    except FileNotFoundError as exc:
        print(str(exc), file=sys.stderr)
        return 1

    if args.command == "summary":
        _print_json(summarize(records))
        return 0

    if args.command == "failures":
        _print_json(failure_records(records))
        return 0

    if args.command == "inspect":
        record = find_record(records, args.trace_id)
        if record is None:
            print(f"Trace not found: {args.trace_id}", file=sys.stderr)
            return 1
        _print_json(record)
        return 0

    parser.print_help()
    return 1


def _print_json(value: Union[Dict[str, Any], List[Dict[str, Any]]]) -> None:
    """Print JSON output for humans and scripts."""

    print(json.dumps(value, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    raise SystemExit(main())
