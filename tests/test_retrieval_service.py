from unittest.mock import Mock

import pytest

from app.rag.retrieval.retrieval_service import PolicyRetrievalService


def test_retrieve_generates_embedding_and_searches():
    embedding_service = Mock()
    embedding_service.embed_query.return_value = [0.1] * 384

    service = PolicyRetrievalService(embedding_service)

    # Replace semantic_search at the module where it is used.
    from unittest.mock import patch

    with patch(
        "app.rag.retrieval.retrieval_service.semantic_search",
        return_value=[{"content": "Annual leave policy"}],
    ) as search_mock:
        result = service.retrieve(
            db=Mock(),
            query="How many annual leaves do I get?",
            country="INDIA",
            category="LEAVE",
        )

    embedding_service.embed_query.assert_called_once_with(
        "How many annual leaves do I get?"
    )
    search_mock.assert_called_once()
    assert result[0]["content"] == "Annual leave policy"


def test_retrieve_rejects_empty_query():
    service = PolicyRetrievalService(Mock())

    with pytest.raises(ValueError, match="Query cannot be empty"):
        service.retrieve(db=Mock(), query="   ")
