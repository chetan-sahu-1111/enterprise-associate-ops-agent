from app.rag.ingestion import ingest_policy_documents


def test_ingestion_pipeline(tmp_path):
    policy_file = tmp_path / "test_policy.md"

    policy_file.write_text(
        "# Annual Leave Policy\n\n" + "Employees are eligible for annual leave. " * 100,
        encoding="utf-8",
    )

    chunks = ingest_policy_documents(
        directory=tmp_path,
        chunk_size=200,
        chunk_overlap=30,
    )

    assert len(chunks) > 1

    for chunk in chunks:
        assert chunk["content"]
        assert chunk["file_name"] == "test_policy.md"
        assert chunk["file_type"] == "markdown"
        assert chunk["source"]
        assert isinstance(chunk["chunk_index"], int)


def test_ingestion_empty_directory(tmp_path):
    chunks = ingest_policy_documents(tmp_path)

    assert chunks == []
