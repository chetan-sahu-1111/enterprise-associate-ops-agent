from sqlalchemy import select
from sqlalchemy.orm import Session

from app.rag.models import PolicyChunkModel


def semantic_search(
    db: Session,
    query_embedding: list[float],
    top_k: int = 5,
    country: str | None = None,
    category: str | None = None,
) -> list[dict]:
    if len(query_embedding) != 384:
        raise ValueError("Query embedding must have 384 dimensions")

    if top_k <= 0:
        raise ValueError("top_k must be greater than zero")

    distance = PolicyChunkModel.embedding.cosine_distance(query_embedding)

    statement = select(
        PolicyChunkModel,
        distance.label("distance"),
    )

    if country:
        statement = statement.where(PolicyChunkModel.country.in_([country, "GLOBAL"]))

    if category:
        statement = statement.where(PolicyChunkModel.category == category)

    statement = statement.order_by(distance).limit(top_k)

    results = db.execute(statement).all()

    return [
        {
            "content": chunk.content,
            "source": chunk.source,
            "file_name": chunk.file_name,
            "country": chunk.country,
            "category": chunk.category,
            "policy_year": chunk.policy_year,
            "similarity": round(1 - distance_score, 4),
        }
        for chunk, distance_score in results
    ]
