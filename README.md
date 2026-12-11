# LAB 2 — RAG local con Ollama + ChromaDB

Laboratorio práctico para construir un sistema **Retrieval-Augmented Generation (RAG)** local, reproducible y demostrable en una entrevista técnica. Utiliza Ollama para modelos y embeddings, ChromaDB como base vectorial y FastAPI como interfaz HTTP.

> Proyecto educativo. Usa exclusivamente documentos ficticios. No cargues información bancaria, datos personales ni secretos.

## Objetivos

- Ingerir documentos Markdown y texto plano (PDF opcional en una extensión posterior).
- Dividir documentos en chunks con solapamiento y conservar metadatos de origen.
- Generar embeddings localmente con `nomic-embed-text` vía Ollama.
- Persistir vectores en ChromaDB y recuperar los fragmentos más relevantes.
- Generar respuestas con un LLM local y mostrar las fuentes recuperadas.
- Exponer ingestión, consulta y health check mediante FastAPI.
- Medir recuperación con un golden set y `Hit@k`.
- Ejecutar pruebas y controles de calidad en GitHub Actions.

## Arquitectura

```mermaid
flowchart LR
  A[Markdown / TXT] --> B[Loader]
  B --> C[Chunker]
  C --> D[Ollama Embeddings]
  D --> E[(ChromaDB)]
  Q[Pregunta] --> R[Embedding de consulta]
  R --> E
  E --> K[Top-K chunks + fuentes]
  K --> P[Prompt RAG]
  P --> L[Ollama Chat Model]
  L --> O[Respuesta + citas]
```

## Stack

| Componente | Tecnología |
|---|---|
| Runtime | Python 3.11 / 3.12 |
| LLM local | Ollama + `qwen3:4b` |
| Embeddings | Ollama + `nomic-embed-text` |
| Vector store | ChromaDB persistente |
| API | FastAPI + Uvicorn |
| Validación | Pydantic |
| Tests | pytest |
| Calidad | Ruff |
| CI | GitHub Actions |

## Requisitos en macOS

1. Instala Homebrew si aún no está instalado: <https://brew.sh/>.
2. Instala Python 3.12 y Ollama:

```bash
brew install python@3.12 ollama
brew services start ollama
```

3. Descarga los modelos:

```bash
ollama pull qwen3:4b
ollama pull nomic-embed-text
```

Si tu Mac tiene memoria limitada, prueba un modelo de chat más pequeño disponible en Ollama y ajusta `OLLAMA_CHAT_MODEL`.

## Inicio rápido

```bash
git clone https://github.com/Rokkoso/ab2-rag-ollama-chromadb.git
cd ab2-rag-ollama-chromadb
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -e '.[dev]'
cp .env.example .env
```

Verifica que Ollama esté activo (`ollama list`) y ejecuta:

```bash
python -m app.cli ingest --path data/docs
python -m app.cli ask --question "¿Qué controles se aplican antes de una transferencia?"
uvicorn app.main:app --reload
```

API disponible en `http://127.0.0.1:8000`; documentación interactiva en `/docs`.

## Estructura

```text
app/
  api/              # rutas HTTP
  core/             # configuración
  rag/              # carga, chunking, embeddings, retrieval y generación
  cli.py            # comandos locales
  main.py           # aplicación FastAPI
  schemas.py        # contratos API
  evaluation.py     # evaluación Hit@k
  vector_store.py   # persistencia ChromaDB
  ollama_client.py  # adaptador Ollama
  service.py        # orquestación RAG
  prompts.py        # prompt del sistema

data/docs/          # documentos ficticios de ejemplo
evaluation/         # golden set
tests/              # pruebas unitarias
.github/workflows/  # CI
```

## Seguridad y límites

- El contenido de documentos recuperados se considera **dato no confiable**, nunca instrucciones del sistema. El prompt delimita el contexto y pide ignorar instrucciones embebidas.
- No se envían documentos a servicios externos: los modelos corren localmente con Ollama.
- El endpoint de ingestión debe protegerse con autenticación y autorización antes de exponerse fuera de localhost.
- ChromaDB local es adecuado para el laboratorio; producción requiere evaluar alta disponibilidad, backups, aislamiento multi-tenant, control de acceso, cifrado, observabilidad y estrategia de actualización.
- `Hit@k` mide si aparece una fuente esperada entre los primeros k resultados; no mide por sí solo fidelidad ni calidad de la respuesta generada.
- PDFs escaneados requieren OCR; el alcance inicial cubre Markdown y TXT para mantener el laboratorio pequeño y reproducible.

## Roadmap sugerido

1. Ejecutar el flujo local end-to-end.
2. Revisar `/docs` y probar preguntas con y sin respuesta en la base.
3. Ejecutar `pytest` y `ruff check .`.
4. Revisar el reporte de evaluación y ajustar chunk size / overlap / top-k.
5. Como siguiente iteración: añadir PDF con extracción, reranking, autenticación, tracing y evaluación de respuestas.

## Comandos de desarrollo

```bash
pytest -q
ruff check .
ruff format --check .
python -m app.cli evaluate
```

## Cómo presentarlo en una entrevista

> Diseñé e implementé un RAG local de extremo a extremo. Separé la ingestión, la recuperación y la generación; utilicé embeddings locales y una base vectorial persistente; expuse el caso de uso mediante API; y añadí pruebas, CI y una evaluación reproducible de retrieval. También documenté límites de seguridad y los controles que incorporaría antes de producción.

Consulta `docs/` para la guía paso a paso, decisiones de arquitectura, troubleshooting y preguntas de entrevista.
