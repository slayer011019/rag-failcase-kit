from rag_failcase_kit import RagLogger


def test_logger_initialization_creates_log_directory(tmp_path):
    log_path = tmp_path / "nested" / "traces.jsonl"

    logger = RagLogger(project="test-project", log_path=log_path)

    assert logger.project == "test-project"
    assert logger.log_path == log_path
    assert log_path.parent.exists()
