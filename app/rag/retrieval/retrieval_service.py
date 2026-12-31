from sqlalchemy.orm import Session

from app.rag.embeddings.embedding_service import EmbeddingService
from app.rag.retrieval.semantic_search import semantic_search


class PolicyRetrievalService:
    def __init__(self, embedding_service: EmbeddingService):
        self.embedding_service = embedding_service

    def retrieve(
        self,
        db: Session,
        query: str,
        top_k: int = 5,
        country: str | None = None,
        category: str | None = None,
    ) -> list[dict]:
        if not query.strip():
            raise ValueError("Query cannot be empty")

        query_embedding = self.embedding_service.embed_query(query)

        return semantic_search(
            db=db,
            query_embedding=query_embedding,
            top_k=top_k,
            country=country,
            category=category,
        )
