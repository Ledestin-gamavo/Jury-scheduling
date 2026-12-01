"""Accord entre l'implémentation du projet et le validateur officiel.

Sur des instances non triviales (générées), on vérifie que le validateur
interne et l'évaluateur de métriques donnent le même verdict et le même
vecteur que ``references/validator.py``, pour les témoins et pour les
plannings produits par Greedy.
"""

from __future__ import annotations

import pytest

from exporters import solution_to_dict
from generation import generate_instance
from metrics import SolutionEvaluator
from metrics.evaluate import METRIC_NAMES
from parsers import instance_from_dict, solution_from_dict
from solvers.greedy import GreedyConfig, GreedySolver
from validation import SolutionValidator, official_validate

INSTANCES = [
    ("small", "balanced", 1),
    ("small", "constrained", 2),
    ("medium", "balanced", 3),
    ("medium", "tight", 4),
]


@pytest.fixture(scope="module", params=INSTANCES, ids=lambda p: f"{p[0]}_{p[1]}")
def generated(request):
    size, variant, seed = request.param
    return generate_instance(size, variant, seed=seed)


def _compare(instance_dict, solution_dict):
    official = official_validate(instance_dict, solution_dict)
    instance = instance_from_dict(instance_dict)
    solution = solution_from_dict(solution_dict, instance=instance)
    internal = SolutionValidator().validate(instance, solution)
    assert internal.valid == official["valid"], (internal.errors[:3], official["errors"][:3])
    if official["valid"]:
        evaluation = SolutionEvaluator().evaluate(instance, solution)
        assert list(evaluation.as_vector()) == [official["metrics"][m] for m in METRIC_NAMES]
        assert evaluation.session_counts_dict() == official["metrics"]["teacher_session_counts"]


def test_witness_metrics_match_official(generated) -> None:
    _compare(generated.instance, generated.witness)


def test_greedy_solution_matches_official(generated) -> None:
    instance = instance_from_dict(generated.instance)
    report = GreedySolver(GreedyConfig(random_seed=0)).solve_with_report(instance)
    _compare(generated.instance, solution_to_dict(report.solution))
