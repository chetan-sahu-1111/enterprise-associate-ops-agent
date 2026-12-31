# import re
from typing import TypedDict


class TextChunk(TypedDict):
    content: str
    chunk_index: int


def chunk_text(
    text: str,
    chunk_size: int = 1000,
    chunk_overlap: int = 150,
) -> list[TextChunk]:
    """
    Split text into overlapping chunks.

    Prefer paragraph, sentence, and word boundaries
    when choosing where a chunk ends.
    """

    if chunk_size <= 0:
        raise ValueError("chunk_size must be positive")

    if chunk_overlap < 0:
        raise ValueError("chunk_overlap cannot be negative")

    if chunk_overlap >= chunk_size:
        raise ValueError("chunk_overlap must be smaller than chunk_size")

    text = text.strip()

    if not text:
        return []

    chunks: list[TextChunk] = []
    start = 0
    chunk_index = 0

    while start < len(text):
        end = min(start + chunk_size, len(text))

        if end < len(text):
            minimum_boundary = start + chunk_size // 2

            # Prefer paragraph, sentence, then word boundaries.
            for separator in ["\n\n", "\n", ". ", " "]:
                boundary = text.rfind(
                    separator,
                    minimum_boundary,
                    end,
                )

                if boundary != -1:
                    end = boundary + len(separator)
                    break

        content = text[start:end].strip()

        if content:
            chunks.append(
                {
                    "content": content,
                    "chunk_index": chunk_index,
                }
            )
            chunk_index += 1

        if end >= len(text):
            break

        start = end - chunk_overlap

    return chunks
