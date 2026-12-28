import json
from pathlib import Path

from ragbench.exporter import export_all
from ragbench.runner import run_benchmark


def test_end_to_end_benchmark_and_exports(tmp_path: Path):
    report = run_benchmark(Path("examples/benchmark_config.json"))
    assert report.num_documents == 6
    assert report.num_queries == 16
    assert len(report.results) > 10

    best = report.results[0]
    assert best.mean_recall_at_k >= 0.70
    assert any(r.pareto_optimal for r in report.results)

    artifacts = export_all(report, tmp_path)
    for kind, path in artifacts.items():
        assert path.exists(), f"Missing exported {kind} artifact"
        assert path.stat().st_size > 100

    parsed = json.loads(artifacts["json"].read_text(encoding="utf-8"))
    assert parsed["run_id"] == report.run_id
    assert len(parsed["results"]) == len(report.results)
