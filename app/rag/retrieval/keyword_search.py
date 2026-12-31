from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.rag.models import PolicyChunkModel


def keyword_search(
    db: Session,
    query: str,
    top_k: int = 5,
    country: str | None = None,
    category: str | None = None,
) -> list[dict]:

    if not query.strip():
        raise ValueError("Query cannot be empty")

    if top_k <= 0:
        raise ValueError("top_k must be greater than zero")

    search_vector = func.to_tsvector(
        "english",
        PolicyChunkModel.content,
    )

    search_query = func.plainto_tsquery("english", query)

    rank = func.ts_rank_cd(search_vector, search_query)

    statement = select(
        PolicyChunkModel,
        rank.label("score"),
    ).where(search_vector.op("@@")(search_query))

    if country:
        statement = statement.where(PolicyChunkModel.country.in_([country, "GLOBAL"]))

    if category:
        statement = statement.where(PolicyChunkModel.category == category)

    statement = statement.order_by(rank.desc()).limit(top_k)

    results = db.execute(statement).all()

    return [
        {
            "content": chunk.content,
            "source": chunk.source,
            "file_name": chunk.file_name,
            "country": chunk.country,
            "category": chunk.category,
            "policy_year": chunk.policy_year,
            "keyword_score": float(score),
        }
        for chunk, score in results
    ]
