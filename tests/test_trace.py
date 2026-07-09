import json

from rag_failcase_kit import RagLogger


def read_first_record(log_path):
    return json.loads(log_path.read_text(encoding="utf-8").splitlines()[0])


def test_trace_saves_jsonl_record(tmp_path):
    log_path = tmp_path / "traces.jsonl"
    logger = RagLogger(project="demo", log_path=log_path)

    with logger.trace("hello") as trace:
        trace.log_answer("world")

    record = read_first_record(log_path)
    assert record["project"] == "demo"
    assert record["query"] == "hello"
    assert record["answer_preview"] == "world"
    assert record["status"] == "success"
    assert record["trace_id"]
    assert isinstance(record["latency_ms"], float)


def test_retrieval_logging_handles_dicts_and_objects(tmp_path):
    class Document:
        page_content = "object document content"
        metadata = {"source": "object.md"}
        score = 0.81

    log_path = tmp_path / "traces.jsonl"
    logger = RagLogger(project="demo", log_path=log_path)

    with logger.trace("query") as trace:
        trace.log_retrieval(
            [
                {"content": "dict document content", "source": "dict.md", "score": 0.95},
                Document(),
            ],
            top_k=2,
            min_score=0.8,
        )

    record = read_first_record(log_path)
    assert record["retrieved_count"] == 2
    assert record["retrieval"]["top_k"] == 2
    assert record["retrieval"]["min_score"] == 0.8
    assert record["retrieval"]["documents"][0]["content_preview"] == "dict document content"
    assert record["retrieval"]["documents"][1]["source"] == "object.md"


def test_fallback_logging(tmp_path):
    log_path = tmp_path / "traces.jsonl"
    logger = RagLogger(project="demo", log_path=log_path)

    with logger.trace("query") as trace:
        trace.log_fallback("no_results", reason="Retriever returned nothing.")

    record = read_first_record(log_path)
    assert record["fallback"]["used"] is True
    assert record["fallback"]["strategy"] == "no_results"
    assert record["fallback"]["reason"] == "Retriever returned nothing."


def test_error_logging_with_explicit_finish(tmp_path):
    log_path = tmp_path / "traces.jsonl"
    logger = RagLogger(project="demo", log_path=log_path)

    with logger.trace("query") as trace:
        trace.log_error(ValueError("bad answer"))
        trace.finish(status="error")

    record = read_first_record(log_path)
    assert record["status"] == "error"
    assert record["error"]["type"] == "ValueError"
    assert record["error"]["message"] == "bad answer"
