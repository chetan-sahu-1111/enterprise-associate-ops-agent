from app.database import SessionLocal
from app.rag.embeddings.embedding_service import EmbeddingService
from app.rag.retrieval.retrieval_service import PolicyRetrievalService


def main():
    embedding_service = EmbeddingService()
    retrieval_service = PolicyRetrievalService(embedding_service)

    questions = [
        "How many annual leaves can an employee take in India?",
        "What expenses are covered during business travel?",
        "What is the sick leave policy?",
    ]

    db = SessionLocal()

    try:
        for question in questions:
            print(f"\nQuestion: {question}")
            print("-" * 70)

            results = retrieval_service.retrieve(
                db=db,
                query=question,
                top_k=3,
            )

            for index, result in enumerate(results, start=1):
                print(f"\nResult {index}")
                print(f"Source: {result['file_name']}")
                print(f"Country: {result['country']}")
                print(f"Category: {result['category']}")
                print(f"Similarity: {result['similarity']}")
                print(f"Content: {result['content'][:500]}")

    finally:
        db.close()


if __name__ == "__main__":
    main()
