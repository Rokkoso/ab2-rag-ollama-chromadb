# LAB 2 — RAG local con Ollama + ChromaDB

[![CI](https://github.com/Rokkoso/ab2-rag-ollama-chromadb/actions/workflows/ci.yml/badge.svg)](https://github.com/Rokkoso/ab2-rag-ollama-chromadb/actions/workflows/ci.yml)

Laboratorio práctico para construir un sistema **Retrieval-Augmented Generation (RAG)** local, reproducible y demostrable en una entrevista técnica. Utiliza Ollama para modelos y embeddings, ChromaDB como base vectorial y FastAPI como interfaz HTTP.

> Proyecto educativo. Usa exclusivamente documentos ficticios. No cargues información bancaria, datos personales ni secretos.

## Objetivos

- Ingerir documentos Markdown y texto plano (PDF opcional en una extensión posterior).
- Dividir documentos en chunks con solapamiento y conservar metadatos de origen.
- Generar embeddings localmente con `nomic-embed-text` vía Ollama.
- Persistir vectores en ChromaDB y recuperar los fragmentos más relevantes.
- Generar respuestas con un LLM local y mostrar las fuentes recuperadas.
- Exponer ingestión, consulta y health check mediante FastAPI.
- Medir la recuperación con un golden set de 12 preguntas: `Hit@1`, `Hit@k` y `MRR`.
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

## Configuración

Todo se ajusta en `.env` (valores por defecto en `.env.example`):

| Variable | Defecto | Para qué |
|---|---|---|
| `OLLAMA_CHAT_MODEL` | `qwen3:4b` | Modelo que redacta la respuesta |
| `OLLAMA_EMBED_MODEL` | `nomic-embed-text` | Modelo de embeddings (documentos y preguntas usan el mismo) |
| `OLLAMA_THINK` | `false` | `false` desactiva el razonamiento previo de modelos como qwen3 (más rápido); `true` lo activa; `auto` usa el default del modelo |
| `CHUNK_SIZE` / `CHUNK_OVERLAP` | `400` / `80` | Tamaño de cada fragmento y solapamiento, en caracteres |
| `TOP_K` | `3` | Fragmentos que se recuperan por pregunta |

Reindexar un documento reemplaza todos sus fragmentos anteriores, así que se puede cambiar `CHUNK_SIZE` y volver a ingerir sin dejar fragmentos antiguos. Si cambias el modelo de embeddings, borra `.chroma/` y reindexa: los vectores de modelos distintos no son comparables.

## Estructura

```text
app/
  main.py           # API FastAPI: /health, /ingest, /ask
  cli.py            # comandos locales: ingest, ask, evaluate
  config.py         # configuración por variables de entorno (.env)
  rag.py            # carga de documentos y chunking con solapamiento
  ollama_client.py  # adaptador Ollama: embeddings y chat
  vector_store.py   # persistencia y búsqueda en ChromaDB
  service.py        # orquestación RAG: ingest y ask
  prompts.py        # prompt con reglas y contexto delimitado
  evaluation.py     # evaluación de retrieval: Hit@1, Hit@k y MRR
  schemas.py        # contratos de la API (Pydantic)

data/docs/          # 5 documentos ficticios (transferencias, continuidad, cambios, incidentes, accesos)
evaluation/         # golden set de 12 preguntas
tests/              # 12 pruebas: chunking, API y flujo completo con embeddings simulados
.github/workflows/  # CI: lint, formato y tests en Python 3.11 y 3.12
```

## Seguridad y límites

- El contenido de documentos recuperados se considera **dato no confiable**, nunca instrucciones del sistema. El prompt delimita el contexto y pide ignorar instrucciones embebidas.
- No se envían documentos a servicios externos: los modelos corren localmente con Ollama.
- El endpoint de ingestión debe protegerse con autenticación y autorización antes de exponerse fuera de localhost.
- ChromaDB local es adecuado para el laboratorio; producción requiere evaluar alta disponibilidad, backups, aislamiento multi-tenant, control de acceso, cifrado, observabilidad y estrategia de actualización.
- `Hit@1`, `Hit@k` y `MRR` miden la recuperación (si la fuente esperada aparece y en qué posición); no miden por sí solos la fidelidad ni la calidad de la respuesta generada.
- La búsqueda vectorial siempre devuelve los fragmentos más cercanos, aunque no sean relevantes; el prompt exige abstenerse si no hay evidencia. En producción se agregaría un umbral de distancia.
- PDFs escaneados requieren OCR; el alcance inicial cubre Markdown y TXT para mantener el laboratorio pequeño y reproducible.

## Roadmap sugerido

1. Ejecutar el flujo local end-to-end.
2. Revisar `/docs` y probar preguntas con y sin respuesta en la base.
3. Ejecutar `pytest` y `ruff check .`.
4. Revisar el reporte de evaluación y ajustar chunk size / overlap / top-k.
5. Como siguiente iteración: umbral de distancia para abstenerse, reranking, PDF con extracción, autenticación, tracing y evaluación de la calidad de las respuestas.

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
