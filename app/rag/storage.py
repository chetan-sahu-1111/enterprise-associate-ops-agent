from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from app.rag.models import PolicyChunkModel


def store_policy_chunks(
    db: Session,
    chunks: list[dict],
    embeddings: list[list[float]],
) -> int:
    if len(chunks) != len(embeddings):
        raise ValueError("Number of chunks and embeddings must match")

    if not chunks:
        return 0

    records = []

    for chunk, embedding in zip(
        chunks,
        embeddings,
        strict=True,
    ):
        if len(embedding) != 384:
            raise ValueError("Embedding must contain 384 dimensions")

        records.append(
            {
                **chunk,
                "embedding": embedding,
            }
        )

    statement = insert(PolicyChunkModel).values(records)

    statement = statement.on_conflict_do_update(
        constraint="uq_policy_source_chunk",
        set_={
            "content": statement.excluded.content,
            "embedding": statement.excluded.embedding,
            "file_name": statement.excluded.file_name,
            "file_type": statement.excluded.file_type,
            "country": statement.excluded.country,
            "category": statement.excluded.category,
            "policy_year": statement.excluded.policy_year,
            "policy_version": statement.excluded.policy_version,
            "scope": statement.excluded.scope,
        },
    )

    db.execute(statement)
    db.commit()

    return len(records)
