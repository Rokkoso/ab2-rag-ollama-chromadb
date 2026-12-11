import json
from pathlib import Path


def evaluate(service, dataset_path: str = "evaluation/golden_set.json", k: int = 4) -> dict:
    dataset = json.loads(Path(dataset_path).read_text(encoding="utf-8"))
    hits, results = 0, []
    for item in dataset:
        vector = service.llm.embed([item["question"]])[0]
        matches = service.store.search(vector, k)
        retrieved = {match["source"] for match in matches}
        hit = bool(retrieved.intersection(item["expected_sources"]))
        hits += int(hit)
        results.append({"question": item["question"], "hit": hit, "retrieved": sorted(retrieved)})
    return {"metric": f"Hit@{k}", "score": hits / len(dataset) if dataset else 0.0,
            "passed": hits, "total": len(dataset), "details": results}
