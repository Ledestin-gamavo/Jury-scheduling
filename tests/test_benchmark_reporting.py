"""Tests du journal et de la synthèse benchmark, sans lancer les solveurs."""
from benchmarking import BenchmarkConfig
from benchmarking.performance_report import PerformanceReport, summarize_results
from benchmarking.result_logger import ResultLogger


def test_result_logger_csv_round_trip(tmp_path):
    rows = [{"method": "greedy", "valid": True, "elapsed_seconds": 1.2},
            {"method": "cpsat", "valid": False, "elapsed_seconds": 2.4}]
    path = ResultLogger().write_csv(rows, tmp_path / "nested" / "runs.csv")
    loaded = ResultLogger().read_csv(path)
    assert len(loaded) == 2
    assert loaded[0]["method"] == "greedy"


def test_performance_report_ignores_invalid_metrics():
    rows = [
        {"method": "greedy", "valid": True, "elapsed_seconds": 1.0,
         "teacher_idle_slots": 4},
        {"method": "greedy", "valid": False, "elapsed_seconds": 3.0,
         "teacher_idle_slots": 999},
    ]
    summary = summarize_results(rows)[0]
    assert summary["valid_rate"] == 0.5
    assert summary["mean_teacher_idle_slots"] == 4.0
    assert summary["mean_elapsed_seconds"] == 2.0
    assert "| greedy |" in PerformanceReport(rows).to_markdown()



def test_benchmark_config_rejects_invalid_seeds():
    import pytest

    with pytest.raises(ValueError):
        BenchmarkConfig(random_seeds=(1, -1))
    with pytest.raises(ValueError):
        BenchmarkConfig(repetitions=0)


def test_result_logger_jsonl(tmp_path):
    import json

    path = ResultLogger().write_jsonl([{"method": "greedy"}, {"method": "hybrid"}],
                                      tmp_path / "runs.jsonl")
    rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]
    assert [row["method"] for row in rows] == ["greedy", "hybrid"]
