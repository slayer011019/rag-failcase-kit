import json

from rag_failcase_kit.cli import main


def test_cli_summary_outputs_counts(tmp_path, capsys):
    log_path = tmp_path / "traces.jsonl"
    records = [
        {"trace_id": "1", "status": "success", "fallback": {"used": False}, "latency_ms": 10},
        {"trace_id": "2", "status": "error", "fallback": {"used": True}, "latency_ms": 30},
    ]
    log_path.write_text(
        "\n".join(json.dumps(record) for record in records) + "\n",
        encoding="utf-8",
    )

    exit_code = main(["summary", str(log_path)])

    captured = capsys.readouterr()
    summary = json.loads(captured.out)
    assert exit_code == 0
    assert summary["total_traces"] == 2
    assert summary["successes"] == 1
    assert summary["failures"] == 1
    assert summary["fallback_used"] == 1
    assert summary["avg_latency_ms"] == 20
