import pytest

from app.rag import chunk_documents, split_text


def test_split_text_preserves_source_and_indexes():
    chunks = split_text("uno dos tres cuatro cinco seis", "sample.md", 12, 3)
    assert len(chunks) >= 2
    assert all(chunk.source == "sample.md" for chunk in chunks)
    assert [chunk.index for chunk in chunks] == list(range(len(chunks)))


def test_split_text_rejects_invalid_overlap():
    with pytest.raises(ValueError):
        split_text("contenido", "sample.md", 10, 10)


def test_chunk_documents_empty_input():
    assert chunk_documents([], 100, 10) == []
