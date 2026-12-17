# Guía de ejecución en macOS

## Preparar entorno

    brew install python@3.12 ollama
    brew services start ollama
    ollama pull qwen3:4b
    ollama pull nomic-embed-text
    git clone https://github.com/Rokkoso/ab2-rag-ollama-chromadb.git
    cd ab2-rag-ollama-chromadb
    python3.12 -m venv .venv
    source .venv/bin/activate
    python -m pip install --upgrade pip
    pip install -e '.[dev]'
    cp .env.example .env

Comprueba Ollama con ollama list. Si falla, ejecuta brew services restart ollama.

## Indexar documentos

    python -m app.cli ingest --path data/docs

El proceso lee Markdown y TXT, crea fragmentos solapados, calcula embeddings locales y los persiste en ChromaDB bajo .chroma/.

## Consultar

    python -m app.cli ask --question "¿Qué controles se aplican antes de una transferencia?"

## API

    uvicorn app.main:app --reload

Abre http://127.0.0.1:8000/docs. Prueba POST /ingest y POST /ask desde Swagger.

## Calidad y evaluación

    ruff check .
    ruff format --check .
    pytest -q
    python -m app.cli evaluate

El reporte muestra cuántos fragmentos hay en el índice y tres métricas sobre 12 preguntas:

- Hit@1: la fuente esperada sale en primer lugar.
- Hit@k: la fuente esperada aparece entre los k primeros resultados (k = TOP_K).
- MRR: promedio de 1/posición de la primera fuente correcta.

Ajusta CHUNK_SIZE, CHUNK_OVERLAP y TOP_K en .env, vuelve a ingerir y compara resultados. Reindexar reemplaza los fragmentos anteriores de cada documento.

## Troubleshooting

- Connection refused en localhost:11434: inicia Ollama con brew services start ollama.
- Modelo no encontrado: descarga qwen3:4b y nomic-embed-text con ollama pull.
- Memoria insuficiente: usa un modelo de chat más pequeño y cambia OLLAMA_CHAT_MODEL.
- La respuesta tarda mucho o muestra el razonamiento del modelo: deja OLLAMA_THINK=false en .env.
- Instalación falla con "requires a different Python": crea el entorno con python3.12, no con 3.13.
- Cambiaste el modelo de embeddings: elimina .chroma/ y reindexa.

## Seguridad

Este laboratorio no incorpora autenticación, autorización, cuotas ni aislamiento de tenants. No publiques la API en una red no confiable. Usa solo documentos ficticios.
