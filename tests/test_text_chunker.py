import pytest

from app.rag.chunking.text_chunker import chunk_text


def test_chunk_text_returns_multiple_chunks():
    text = "This is a test sentence. " * 100

    chunks = chunk_text(
        text,
        chunk_size=200,
        chunk_overlap=30,
    )

    assert len(chunks) > 1


def test_chunk_text_preserves_chunk_indexes():
    text = "This is a test sentence. " * 100

    chunks = chunk_text(text, 200, 30)

    for index, chunk in enumerate(chunks):
        assert chunk["chunk_index"] == index


def test_empty_text_returns_empty_list():
    assert chunk_text("") == []


def test_invalid_overlap_raises_error():
    with pytest.raises(ValueError):
        chunk_text("Hello world", 100, 100)


def test_invalid_chunk_size_raises_error():
    with pytest.raises(ValueError):
        chunk_text("Hello world", 0, 0)
