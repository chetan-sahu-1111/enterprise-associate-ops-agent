import pytest

from app.rag.retrieval.semantic_search import semantic_search


def test_semantic_search_rejects_wrong_embedding_dimension():
    with pytest.raises(ValueError, match="384 dimensions"):
        semantic_search(db=None, query_embedding=[0.1, 0.2])


def test_semantic_search_rejects_invalid_top_k():
    with pytest.raises(ValueError, match="greater than zero"):
        semantic_search(
            db=None,
            query_embedding=[0.1] * 384,
            top_k=0,
        )
