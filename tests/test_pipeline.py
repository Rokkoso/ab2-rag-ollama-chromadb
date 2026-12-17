"""Flujo completo sin Ollama: embeddings simulados y ChromaDB real en carpeta temporal."""

import hashlib
import json
import math
import re

import pytest

from app.config import Settings
from app.evaluation import evaluate
from app.ollama_client import strip_reasoning
from app.service import RAGService
from app.vector_store import VectorStore

DIM = 1024


def fake_embedding(text: str) -> list[float]:
    """Bolsa de palabras con hashing: textos con palabras en común quedan cerca."""
    vector = [0.0] * DIM
    for word in re.findall(r"\w+", text.lower()):
        vector[int(hashlib.md5(word.encode()).hexdigest(), 16) % DIM] += 1.0
    norm = math.sqrt(sum(v * v for v in vector)) or 1.0
    return [v / norm for v in vector]


class FakeLLM:
    def __init__(self):
        self.last_context = ""

    def embed(self, texts):
        return [fake_embedding(t) for t in texts]

    def answer(self, question, context):
        self.last_context = context
        return "Respuesta basada en [1]."


@pytest.fixture
def service(tmp_path, monkeypatch):
    monkeypatch.setenv("ANONYMIZED_TELEMETRY", "False")
    settings = Settings(
        _env_file=None,
        chroma_path=str(tmp_path / "chroma"),
        chunk_size=120,
        chunk_overlap=20,
        top_k=2,
    )
    store = VectorStore(settings.chroma_path, "test")
    return RAGService(settings, ollama_client=FakeLLM(), vector_store=store)


@pytest.fixture
def docs(tmp_path):
    folder = tmp_path / "docs"
    folder.mkdir()
    (folder / "cambios.md").write_text(
        "Los pasos a producción se ejecutan en la ventana de mantenimiento nocturna. "
        "Todo cambio requiere plan de reversa y aprobación del comité de cambios.",
        encoding="utf-8",
    )
    (folder / "accesos.md").write_text(
        "Los accesos se revisan cada trimestre. Las cuentas de administración usan "
        "autenticación multifactor y son nominativas.",
        encoding="utf-8",
    )
    return folder


def test_ingest_and_ask_returns_answer_with_sources(service, docs):
    assert service.ingest(str(docs)) > 0
    result = service.ask("¿Cuándo se revisan los accesos?")
    assert result["answer"]
    assert result["sources"][0]["source"].endswith("accesos.md")
    assert "[1]" in service.llm.last_context


def test_ask_without_ingest_says_so(service):
    result = service.ask("¿Algo?")
    assert result["sources"] == []
    assert "ingiere" in result["answer"]


def test_reingest_with_smaller_chunks_leaves_no_stale_chunks(service, docs):
    service.ingest(str(docs))
    service.settings.chunk_size = 400  # menos fragmentos por documento
    service.settings.chunk_overlap = 50
    indexed = service.ingest(str(docs))
    assert service.store.count() == indexed


def test_evaluate_reports_hit_at_1_hit_at_k_and_mrr(service, docs, tmp_path):
    service.ingest(str(docs))
    golden = tmp_path / "golden.json"
    golden.write_text(
        json.dumps(
            [
                {
                    "question": "revisión de accesos cada trimestre",
                    "expected_sources": [str(docs / "accesos.md")],
                },
                {
                    "question": "ventana de mantenimiento para pasos a producción",
                    "expected_sources": [str(docs / "cambios.md")],
                },
            ]
        ),
        encoding="utf-8",
    )
    report = evaluate(service, str(golden), k=2)
    assert report["questions"] == 2
    assert report["hit@1"] == 1.0
    assert report["hit@2"] == 1.0
    assert report["mrr"] == 1.0
    assert report["chunks_in_index"] == service.store.count()


@pytest.mark.parametrize(
    "raw,expected",
    [
        ("<think>razono...</think>\nLa respuesta [1].", "La respuesta [1]."),
        ("Sin bloque de razonamiento.", "Sin bloque de razonamiento."),
        ("<THINK>a\nb</THINK> ok", "ok"),
    ],
)
def test_strip_reasoning(raw, expected):
    assert strip_reasoning(raw) == expected
