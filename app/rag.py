from collections.abc import Iterable
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Chunk:
    text: str
    source: str
    index: int


def load_documents(path: str | Path) -> list[tuple[str, str]]:
    root = Path(path)
    if not root.exists():
        raise FileNotFoundError(f"Document path does not exist: {root}")
    docs = []
    for file_path in sorted(root.rglob("*")):
        if file_path.is_file() and file_path.suffix.lower() in {".md", ".txt"}:
            content = file_path.read_text(encoding="utf-8").strip()
            if content:
                docs.append((content, str(file_path)))
    return docs


def split_text(text: str, source: str, chunk_size: int, overlap: int) -> list[Chunk]:
    if chunk_size <= 0:
        raise ValueError("chunk_size must be greater than zero")
    if overlap < 0 or overlap >= chunk_size:
        raise ValueError("overlap must be >= 0 and smaller than chunk_size")
    normalized = " ".join(text.split())
    if not normalized:
        return []
    chunks, start, index = [], 0, 0
    while start < len(normalized):
        end = min(start + chunk_size, len(normalized))
        if end < len(normalized):
            boundary = normalized.rfind(" ", start, end)
            if boundary > start:
                end = boundary
        piece = normalized[start:end].strip()
        if piece:
            chunks.append(Chunk(piece, source, index))
            index += 1
        if end >= len(normalized):
            break
        start = max(end - overlap, start + 1)
    return chunks


def chunk_documents(
    documents: Iterable[tuple[str, str]], chunk_size: int, overlap: int
) -> list[Chunk]:
    return [
        chunk
        for text, source in documents
        for chunk in split_text(text, source, chunk_size, overlap)
    ]
