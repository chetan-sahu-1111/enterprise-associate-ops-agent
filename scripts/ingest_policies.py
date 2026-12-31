from pathlib import Path

from app.database import SessionLocal
from app.rag.embeddings.embedding_service import (
    EmbeddingService,
)
from app.rag.ingestion import ingest_policy_documents
from app.rag.init_db import initialize_rag_database
from app.rag.storage import store_policy_chunks

POLICY_DIRECTORY = Path("data/policies")


def main() -> None:
    print("Starting policy ingestion...")

    # Step 1: Initialize database table.
    initialize_rag_database()
    print("Database initialized.")

    # Step 2: Load, chunk and enrich policy documents.
    chunks = ingest_policy_documents(
        directory=POLICY_DIRECTORY,
        chunk_size=1000,
        chunk_overlap=150,
    )

    if not chunks:
        print("No policy chunks found.")
        return

    print(f"Generated {len(chunks)} policy chunks.")

    # Step 3: Generate embeddings.
    embedding_service = EmbeddingService()

    texts = [chunk["content"] for chunk in chunks]

    embeddings = embedding_service.embed_documents(texts)

    print(f"Generated {len(embeddings)} embeddings.")

    # Step 4: Store chunks and embeddings.
    db = SessionLocal()

    try:
        stored_count = store_policy_chunks(
            db=db,
            chunks=chunks,
            embeddings=embeddings,
        )

        print(f"Stored {stored_count} policy chunks.")

    finally:
        db.close()

    print("Policy ingestion completed successfully.")


if __name__ == "__main__":
    main()
