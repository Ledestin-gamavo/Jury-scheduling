"""Tests du solveur glouton."""
from solvers.greedy import GreedyConfig, GreedySolver
from validation import SolutionValidator


def test_greedy_builds_a_valid_solution(demo_instance):
    report = GreedySolver(GreedyConfig(random_seed=17)).solve_with_report(demo_instance)
    assert report.valid
    assert report.solution is not None
    assert SolutionValidator().validate(demo_instance, report.solution).valid


def test_greedy_is_reproducible_with_fixed_seed(demo_instance):
    config = GreedyConfig(random_seed=23)
    first = GreedySolver(config).solve_with_report(demo_instance)
    second = GreedySolver(config).solve_with_report(demo_instance)
    assert first.valid and second.valid
    assert first.solution.sorted_sessions() == second.solution.sorted_sessions()


# ----------------------------------------------------------------------
# Instances générées (non triviales) et budget
# ----------------------------------------------------------------------
import time  # noqa: E402

import pytest  # noqa: E402

from generation import generate_instance  # noqa: E402
from parsers import instance_from_dict  # noqa: E402


@pytest.mark.parametrize("size, variant", [("small", "balanced"), ("medium", "balanced")])
def test_greedy_is_valid_on_balanced_generated_instances(size, variant):
    instance = instance_from_dict(generate_instance(size, variant, seed=31).instance)
    report = GreedySolver(GreedyConfig(random_seed=0)).solve_with_report(instance)
    assert report.valid, (report.status, report.unplaced_students[:5])
    assert SolutionValidator().validate(instance, report.solution).valid


@pytest.mark.parametrize("size, variant", [("small", "tight"), ("medium", "constrained"),
                                           ("medium", "tight")])
def test_greedy_never_returns_a_violation_other_than_missing_sessions(size, variant):
    """Greedy est une heuristique : il peut échouer sur une instance solvable,
    mais les séances qu'il place respectent toujours toutes les contraintes."""
    instance = instance_from_dict(generate_instance(size, variant, seed=31).instance)
    report = GreedySolver(GreedyConfig(random_seed=0)).solve_with_report(instance)
    errors = SolutionValidator().validate(instance, report.solution).errors
    assert all("[COVERAGE]" in e for e in errors), errors[:3]
    assert report.valid == (not errors)
    assert report.valid or report.status.value == "incomplete"


def test_greedy_rejects_invalid_time_limit():
    with pytest.raises(ValueError):
        GreedyConfig(time_limit_seconds=0)
    with pytest.raises(ValueError):
        GreedyConfig(time_limit_seconds=True)
    assert GreedyConfig(time_limit_seconds=None).time_limit_seconds is None


def test_greedy_repair_stops_at_the_deadline():
    instance = instance_from_dict(generate_instance("medium", "tight", seed=9).instance)
    config = GreedyConfig(random_seed=0, time_limit_seconds=0.05, max_repair_iterations=10_000)
    started = time.perf_counter()
    GreedySolver(config).solve_with_report(instance)
    # Construction + au plus un tour de réparation après l'échéance.
    assert time.perf_counter() - started < 5.0
