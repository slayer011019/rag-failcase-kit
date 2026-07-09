import json

from rag_failcase_kit.writer import JsonlWriter


def test_writer_appends_single_json_line(tmp_path):
    log_path = tmp_path / "logs" / "trace.jsonl"
    writer = JsonlWriter(log_path)

    writer.write({"trace_id": "abc", "status": "success"})

    lines = log_path.read_text(encoding="utf-8").splitlines()
    assert len(lines) == 1
    assert json.loads(lines[0]) == {"trace_id": "abc", "status": "success"}
