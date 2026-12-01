"""Tests de la campagne conforme au protocole."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from benchmarking import METHODS, CampaignConfig, campaign_markdown, run_campaign
from benchmarking.campaign import MethodOutcome

ROOT = Path(__file__).resolve().parents[1]
DEMO = ROOT / "examples" / "demo_instance.json"


def test_config_defaults_follow_the_protocol() -> None:
    config = CampaignConfig()
    assert config.seeds == (0, 1, 2, 3, 4)
    assert config.budget_seconds == 60.0
    with pytest.raises(ValueError):
        CampaignConfig(methods=("unknown",))


def test_campaign_writes_runs_solutions_and_official_reports(tmp_path: Path) -> None:
    config = CampaignConfig(
        methods=("greedy",), seeds=(0, 1), budget_seconds=10, output_dir=str(tmp_path)
    )
    rows = run_campaign([DEMO], config)
    assert len(rows) == 2
    for row in rows:
        assert row["valid"] and row["official_valid"] and row["stop_status"] == "valid"
        for key in (
            "load_seconds",
            "construction_seconds",
            "search_seconds",
            "solve_seconds",
            "export_seconds",
            "validation_seconds",
            "time_to_first_valid_seconds",
            "teacher_presence_days",
            "distinct_jury_pairs",
        ):
            assert row[key] is not None, key
        assert Path(row["solution_file"]).exists()
        report = json.loads(Path(row["validation_file"]).read_text(encoding="utf-8"))
        assert report["valid"] is True
    assert len((tmp_path / "runs.jsonl").read_text(encoding="utf-8").splitlines()) == 2
    assert (tmp_path / "runs.csv").exists()
    env = json.loads((tmp_path / "environment.json").read_text(encoding="utf-8"))
    assert env["python"] and env["config"]["seeds"] == [0, 1]


def test_failures_stay_visible(tmp_path: Path, monkeypatch) -> None:
    from core.solution import Solution

    def broken(instance, seed, budget, config):
        raise RuntimeError("panne simulée")

    def empty(instance, seed, budget, config):
        return MethodOutcome(Solution(instance_id=instance.instance_id), "incomplete", 0.0, 0.0)

    monkeypatch.setitem(METHODS, "broken", broken)
    monkeypatch.setitem(METHODS, "empty", empty)
    config = CampaignConfig(
        methods=("greedy", "broken", "empty"), seeds=(0,), output_dir=str(tmp_path)
    )
    rows = {r["method"]: r for r in run_campaign([DEMO], config)}
    assert rows["broken"]["stop_status"] == "error" and "panne" in rows["broken"]["error"]
    assert rows["empty"]["stop_status"] == "no_valid_solution"
    assert rows["empty"]["teacher_presence_days"] is None  # pas de métrique sans validité
    markdown = campaign_markdown(rows.values())
    assert "Exécutions non valides" in markdown and "panne" in markdown
    assert "Comparaison à la référence" in markdown


def test_hybrid_is_registered_and_valid_on_demo(tmp_path: Path) -> None:
    config = CampaignConfig(
        methods=("hybrid",), seeds=(0,), budget_seconds=10, output_dir=str(tmp_path)
    )
    (row,) = run_campaign([DEMO], config)
    assert "hybrid" in METHODS
    assert row["valid"] is True, row
    assert row["solve_seconds"] <= 10.5
