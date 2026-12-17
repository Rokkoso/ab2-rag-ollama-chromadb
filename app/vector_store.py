from pathlib import Path

import chromadb

from app.rag import Chunk


class VectorStore:
    def __init__(self, path: str, collection_name: str):
        Path(path).mkdir(parents=True, exist_ok=True)
        self.client = chromadb.PersistentClient(path=path)
        self.collection = self.client.get_or_create_collection(
            name=collection_name, metadata={"hnsw:space": "cosine"}
        )

    def upsert(self, chunks: list[Chunk], embeddings: list[list[float]]) -> int:
        if not chunks:
            return 0
        if len(chunks) != len(embeddings):
            raise ValueError("Each chunk must have exactly one embedding")
        # Reindexar un documento reemplaza todos sus fragmentos: si ahora tiene menos (por
        # ejemplo, al cambiar CHUNK_SIZE), no quedan fragmentos antiguos mezclados.
        for source in {c.source for c in chunks}:
            self.collection.delete(where={"source": source})
        self.collection.upsert(
            ids=[f"{c.source}:{c.index}" for c in chunks],
            documents=[c.text for c in chunks],
            metadatas=[{"source": c.source, "chunk_index": c.index} for c in chunks],
            embeddings=embeddings,
        )
        return len(chunks)

    def count(self) -> int:
        return self.collection.count()

    def search(self, embedding: list[float], top_k: int) -> list[dict]:
        count = self.collection.count()
        if count == 0:
            return []
        result = self.collection.query(
            query_embeddings=[embedding],
            n_results=min(top_k, count),
            include=["documents", "metadatas", "distances"],
        )
        return [
            {
                "text": doc,
                "source": result["metadatas"][0][i]["source"],
                "chunk_index": result["metadatas"][0][i]["chunk_index"],
                "distance": result["distances"][0][i],
            }
            for i, doc in enumerate(result["documents"][0])
        ]
