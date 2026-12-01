"""Tests du recuit simulé (solveur, configuration et intégration à la campagne)."""

from __future__ import annotations

import time
from pathlib import Path

import pytest

from core.solution import Solution
from generation import generate_instance
from parsers import instance_from_dict
from preprocessing import build_preprocessing
from solvers.annealing import AnnealingConfig, AnnealingSolver, AnnealingStatus
from solvers.greedy import GreedyConfig, GreedySolver
from validation import SolutionValidator, official_validate

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture(scope="module")
def start():
    """Instance moyenne générée et solution Greedy valide de départ."""
    instance = instance_from_dict(generate_instance("medium", "balanced", seed=4).instance)
    context = build_preprocessing(instance, prune_unavailable_teachers=True)
    greedy = GreedySolver(GreedyConfig(random_seed=0)).solve_with_report(instance, context=context)
    assert greedy.valid
    return instance, context, greedy.solution


def test_annealing_never_worse_and_valid(start) -> None:
    instance, context, solution = start
    report = AnnealingSolver(AnnealingConfig(time_limit_seconds=3)).improve_with_report(
        instance, solution, context=context
    )
    assert report.valid
    assert SolutionValidator().validate(instance, report.solution).valid
    assert report.final_evaluation.total_score <= report.initial_evaluation.total_score
    assert report.status in (AnnealingStatus.IMPROVED, AnnealingStatus.NO_IMPROVEMENT)
    assert report.accepted > 0 and report.initial_temperature > 0


def test_annealing_result_passes_the_official_validator(start) -> None:
    from exporters.json_exporter import solution_to_dict

    instance, context, solution = start
    best = AnnealingSolver(AnnealingConfig(time_limit_seconds=2)).improve(
        instance, solution, context=context
    )
    raw = generate_instance("medium", "balanced", seed=4).instance
    assert official_validate(raw, solution_to_dict(best))["valid"]


def test_annealing_improves_greedy_on_a_medium_instance(start) -> None:
    instance, context, solution = start
    report = AnnealingSolver(AnnealingConfig(time_limit_seconds=5)).improve_with_report(
        instance, solution, context=context
    )
    assert report.gain > 0
    assert report.new_best > 0


def test_annealing_respects_its_time_limit(start) -> None:
    instance, context, solution = start
    started = time.perf_counter()
    AnnealingSolver(AnnealingConfig(time_limit_seconds=1)).improve(
        instance, solution, context=context
    )
    assert time.perf_counter() - started < 2.0


def test_annealing_is_reproducible_with_an_iteration_cap(start) -> None:
    instance, context, solution = start
    config = AnnealingConfig(random_seed=7, time_limit_seconds=30, max_iterations=200)
    a = AnnealingSolver(config).improve(instance, solution, context=context)
    b = AnnealingSolver(config).improve(instance, solution, context=context)
    assert a.sessions == b.sessions


def test_annealing_rejects_an_invalid_input(start) -> None:
    instance, context, _ = start
    empty = Solution(instance_id=instance.instance_id)
    report = AnnealingSolver(AnnealingConfig(time_limit_seconds=1)).improve_with_report(
        instance, empty, context=context
    )
    assert report.status is AnnealingStatus.INVALID_INPUT
    assert len(report.solution) == 0


@pytest.mark.parametrize(
    "kwargs",
    [
        {"time_limit_seconds": 0},
        {"initial_acceptance": 1.0},
        {"final_temperature_ratio": 0},
        {"restart_after": 0},
        {"initial_temperature": -1.0},
    ],
)
def test_config_rejects_invalid_values(kwargs) -> None:
    with pytest.raises(ValueError):
        AnnealingConfig(**kwargs)


def test_temperature_decreases_geometrically() -> None:
    config = AnnealingConfig(final_temperature_ratio=0.01)
    assert config.temperature(10.0, 0.0) == pytest.approx(10.0)
    assert config.temperature(10.0, 0.5) == pytest.approx(1.0)
    assert config.temperature(10.0, 1.0) == pytest.approx(0.1)


def test_annealing_is_registered_in_the_campaign(tmp_path: Path) -> None:
    from benchmarking import METHODS, CampaignConfig, run_campaign

    assert "annealing" in METHODS
    config = CampaignConfig(
        methods=("annealing",), seeds=(0,), budget_seconds=4, output_dir=str(tmp_path)
    )
    (row,) = run_campaign([ROOT / "examples" / "demo_instance.json"], config)
    assert row["valid"] is True, row
    assert row["solve_seconds"] <= 4.5
