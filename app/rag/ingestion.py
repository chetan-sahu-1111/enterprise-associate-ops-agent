from pathlib import Path
from typing import TypedDict

from app.rag.chunking.text_chunker import chunk_text
from app.rag.loaders.markdown_loader import (
    load_markdown_documents,
)
from app.rag.metadata import (
    extract_policy_metadata,
)


class PolicyChunk(TypedDict):
    content: str
    source: str
    file_name: str
    file_type: str
    chunk_index: int
    country: str
    category: str
    policy_year: int | None
    policy_version: str
    scope: str


def ingest_policy_documents(
    directory: str | Path,
    chunk_size: int = 1000,
    chunk_overlap: int = 150,
) -> list[PolicyChunk]:

    documents = load_markdown_documents(directory)

    all_chunks: list[PolicyChunk] = []

    for document in documents:
        metadata = extract_policy_metadata(document["file_name"])

        chunks = chunk_text(
            text=document["content"],
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
        )

        for chunk in chunks:
            all_chunks.append(
                {
                    "content": chunk["content"],
                    "source": document["source"],
                    "file_name": document["file_name"],
                    "file_type": document["file_type"],
                    "chunk_index": chunk["chunk_index"],
                    **metadata,
                }
            )

    return all_chunks
