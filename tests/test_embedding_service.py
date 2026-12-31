import numpy as np
import pytest

from app.rag.embeddings.embedding_service import (
    EmbeddingService,
)


class FakeEmbeddingModel:
    def encode(
        self,
        texts,
        **kwargs,
    ):
        if isinstance(texts, str):
            return np.array([0.1] * 384)

        return np.array([[0.1] * 384 for _ in texts])


def test_embed_documents():
    service = EmbeddingService(model=FakeEmbeddingModel())

    embeddings = service.embed_documents(["Annual leave policy", "Travel policy"])

    assert len(embeddings) == 2
    assert len(embeddings[0]) == 384


def test_embed_query():
    service = EmbeddingService(model=FakeEmbeddingModel())

    embedding = service.embed_query("How many annual leaves do I get?")

    assert len(embedding) == 384


def test_empty_documents():
    service = EmbeddingService(model=FakeEmbeddingModel())

    assert service.embed_documents([]) == []


def test_empty_query():
    service = EmbeddingService(model=FakeEmbeddingModel())

    with pytest.raises(ValueError):
        service.embed_query("   ")
