from fastapi import FastAPI, HTTPException

from app.config import get_settings
from app.ollama_client import OllamaClient
from app.schemas import AskRequest, AskResponse, IngestRequest, IngestResponse
from app.service import RAGService

app = FastAPI(
    title="LAB 2 — Local RAG API",
    description="RAG local con Ollama, embeddings y ChromaDB.",
    version="1.0.0",
)


@app.get("/health")
def health():
    ready = OllamaClient(get_settings()).is_ready()
    return {"status": "ok" if ready else "degraded", "ollama": ready}


@app.post("/ingest", response_model=IngestResponse)
def ingest(request: IngestRequest):
    try:
        return IngestResponse(chunks_indexed=RAGService(get_settings()).ingest(request.path))
    except (FileNotFoundError, ValueError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"Ingestion failed: {exc}") from exc


@app.post("/ask", response_model=AskResponse)
def ask(request: AskRequest):
    try:
        return AskResponse(**RAGService(get_settings()).ask(request.question, request.top_k))
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"RAG query failed: {exc}") from exc
