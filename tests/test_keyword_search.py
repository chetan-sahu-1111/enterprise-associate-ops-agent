import pytest

from app.rag.retrieval.keyword_search import keyword_search


def test_keyword_search_rejects_empty_query():
    with pytest.raises(ValueError, match="Query cannot be empty"):
        keyword_search(db=None, query=" ")


def test_keyword_search_rejects_invalid_top_k():
    with pytest.raises(ValueError, match="greater than zero"):
        keyword_search(db=None, query="annual leave", top_k=0)
