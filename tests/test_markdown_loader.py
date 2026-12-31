from app.rag.loaders.markdown_loader import (
    load_markdown_documents,
)


def test_load_markdown_documents():
    documents = load_markdown_documents("data/policies")

    assert len(documents) >= 1

    for document in documents:
        assert document["content"]
        assert document["file_name"].endswith(".md")
        assert document["file_type"] == "markdown"
        assert document["source"]
