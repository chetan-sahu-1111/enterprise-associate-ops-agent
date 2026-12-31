from pathlib import Path
from typing import TypedDict


class PolicyDocument(TypedDict):
    content: str
    source: str
    file_name: str
    file_type: str


def load_markdown_documents(
    directory: str | Path,
) -> list[PolicyDocument]:
    """
    Load all Markdown policy documents from a directory.
    """
    policy_dir = Path(directory)

    if not policy_dir.exists():
        raise FileNotFoundError(f"Policy directory not found: {policy_dir}")

    documents: list[PolicyDocument] = []

    for file_path in sorted(policy_dir.glob("*.md")):
        content = file_path.read_text(encoding="utf-8").strip()

        if not content:
            continue

        documents.append(
            {
                "content": content,
                "source": str(file_path),
                "file_name": file_path.name,
                "file_type": "markdown",
            }
        )

    return documents
