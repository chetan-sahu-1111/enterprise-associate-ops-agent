import pytest

from app.database import SessionLocal
from app.rag.init_db import initialize_rag_database
from app.rag.models import PolicyChunkModel
from app.rag.storage import store_policy_chunks


@pytest.fixture
def db_session():
    initialize_rag_database()

    db = SessionLocal()

    try:
        yield db
    finally:
        db.query(PolicyChunkModel).filter(
            PolicyChunkModel.source == "test_policy.md"
        ).delete()
        db.commit()
        db.close()


def test_store_policy_chunk(db_session):
    chunk = {
        "content": "Employees receive annual leave.",
        "source": "test_policy.md",
        "file_name": "test_policy.md",
        "file_type": "markdown",
        "chunk_index": 0,
        "country": "INDIA",
        "category": "LEAVE",
        "policy_year": 2026,
        "policy_version": "1.0",
        "scope": "COUNTRY",
    }

    embedding = [0.1] * 384

    count = store_policy_chunks(
        db_session,
        [chunk],
        [embedding],
    )

    assert count == 1

    saved = (
        db_session.query(PolicyChunkModel)
        .filter_by(
            source="test_policy.md",
            chunk_index=0,
        )
        .first()
    )

    assert saved is not None
    assert saved.country == "INDIA"
    assert saved.category == "LEAVE"
    assert len(saved.embedding) == 384


def test_embedding_count_mismatch(db_session):
    with pytest.raises(ValueError):
        store_policy_chunks(
            db_session,
            [{"content": "Test"}],
            [],
        )
