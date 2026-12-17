# Guion para entrevista técnica

## Pitch de 60–90 segundos

Construí un laboratorio RAG local para demostrar el ciclo completo de una solución GenAI con recuperación de conocimiento. La ingestión separa documentos en fragmentos con metadatos; Ollama genera embeddings localmente; ChromaDB recupera los fragmentos semánticamente; y un modelo local genera una respuesta fundamentada que devuelve fuentes. Separé componentes para facilitar pruebas, expuse el servicio con FastAPI y agregué CI con lint, formato y pruebas automatizadas.

## Decisiones

- RAG en vez de fine-tuning: actualiza conocimiento sin reentrenar y mantiene trazabilidad a documentos.
- Ollama local: evita enviar documentos a APIs externas durante el laboratorio.
- ChromaDB: almacenamiento vectorial persistente sencillo para una POC.
- FastAPI: contratos HTTP tipados y OpenAPI automático.
- Hit@1, Hit@k y MRR: miden si la fuente esperada aparece entre los primeros resultados y en qué posición, sobre un golden set de 12 preguntas y 14 fragmentos.

## Preguntas para preparar

1. ¿Qué problema resuelve RAG y cuándo no lo elegirías?
2. ¿Cómo afectan tamaño de chunk y overlap a precisión, latencia y costo?
3. ¿Qué es un embedding y por qué documentos y consultas deben usar el mismo modelo?
4. ¿Qué representa la distancia cosine y por qué no equivale a una probabilidad?
5. ¿Cómo evitar respuestas sin sustento? Umbral, abstención, citas y evaluación.
6. ¿Cómo mitigar prompt injection? Tratar el contexto como dato no confiable y aplicar controles adicionales.
7. ¿Qué cambiarías para producción? Identidad, autorización, aislamiento tenant, cifrado, backups, observabilidad, límites y evaluación continua.

## Evolución a producción

- Ingestión asíncrona con colas y estados de procesamiento.
- Originales en object storage y metadatos versionados.
- Vector DB administrada, backups y recuperación probada.
- OIDC, RBAC, cuotas, rate limiting y segregación por tenant.
- Observabilidad de latencia, tokens, retrieval score, errores y costo.
- Evaluación offline/online de retrieval y calidad de respuesta.
- Protección frente a prompt injection y fuga de datos.
