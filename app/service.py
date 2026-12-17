from app.config import Settings
from app.ollama_client import OllamaClient
from app.rag import chunk_documents, load_documents
from app.vector_store import VectorStore


class RAGService:
    def __init__(self, settings: Settings, ollama_client=None, vector_store=None):
        self.settings = settings
        self.llm = ollama_client or OllamaClient(settings)
        self.store = vector_store or VectorStore(settings.chroma_path, settings.chroma_collection)

    def ingest(self, path: str) -> int:
        documents = load_documents(path)
        chunks = chunk_documents(documents, self.settings.chunk_size, self.settings.chunk_overlap)
        embeddings = self.llm.embed([chunk.text for chunk in chunks])
        return self.store.upsert(chunks, embeddings)

    def ask(self, question: str, top_k: int | None = None) -> dict:
        query_embedding = self.llm.embed([question])[0]
        matches = self.store.search(query_embedding, top_k or self.settings.top_k)
        if not matches:
            return {
                "answer": "No encontré documentos para responder. Primero ingiere información.",
                "sources": [],
            }
        context = "\n\n".join(f"[{i}] {m['text']}" for i, m in enumerate(matches, 1))
        sources = [
            {
                "reference": i,
                "source": m["source"],
                "chunk_index": m["chunk_index"],
                "distance": m["distance"],
            }
            for i, m in enumerate(matches, 1)
        ]
        return {"answer": self.llm.answer(question, context), "sources": sources}
