import json
from pathlib import Path
from time import perf_counter


def evaluate_dataset(path: Path, runner) -> dict:
    cases = json.loads(path.read_text(encoding="utf-8"))
    results = []
    for case in cases["cases"]:
        started = perf_counter()
        result = runner(case)
        results.append(
            {
                "id": case["id"],
                "kind": case["kind"],
                "passed": bool(result.get("passed")),
                "latency_ms": round((perf_counter() - started) * 1000),
                "tokens": result.get("tokens", 0),
                "estimated_cost": result.get("estimated_cost", 0.0),
                "metrics": result.get("metrics", {}),
            }
        )
    return {
        "dataset_version": cases["version"],
        "total": len(results),
        "passed": sum(item["passed"] for item in results),
        "results": results,
    }
