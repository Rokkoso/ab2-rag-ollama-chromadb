"""Evaluación de la recuperación (retrieval) con un golden set.

Métricas:
- Hit@1: la fuente esperada es el PRIMER resultado. Es la más exigente.
- Hit@k: la fuente esperada aparece entre los k primeros resultados.
- MRR (Mean Reciprocal Rank): promedio de 1/posición de la primera fuente correcta;
  premia que la respuesta correcta aparezca más arriba.

Miden la búsqueda, no la calidad de la respuesta generada por el modelo.
"""

import json
from pathlib import Path


def evaluate(service, dataset_path: str = "evaluation/golden_set.json", k: int = 3) -> dict:
    dataset = json.loads(Path(dataset_path).read_text(encoding="utf-8"))
    total_chunks = service.store.count()
    hit1 = hitk = 0
    reciprocal_ranks, details = [], []
    for item in dataset:
        vector = service.llm.embed([item["question"]])[0]
        ranked = [m["source"] for m in service.store.search(vector, k)]
        expected = set(item["expected_sources"])
        rank = next((i for i, src in enumerate(ranked, 1) if src in expected), None)
        hit1 += int(rank == 1)
        hitk += int(rank is not None)
        reciprocal_ranks.append(1 / rank if rank else 0.0)
        details.append(
            {
                "question": item["question"],
                "rank": rank,
                "retrieved": ranked,
                "expected": sorted(expected),
            }
        )
    n = len(dataset) or 1
    return {
        "chunks_in_index": total_chunks,
        "questions": len(dataset),
        "hit@1": round(hit1 / n, 3),
        f"hit@{k}": round(hitk / n, 3),
        "mrr": round(sum(reciprocal_ranks) / n, 3),
        "details": details,
    }
