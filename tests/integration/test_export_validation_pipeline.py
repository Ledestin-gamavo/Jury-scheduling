"""Intégration validation → métriques → export."""
import json

from exporters import export_solution_json
from metrics import SolutionEvaluator
from validation import SolutionValidator


def test_valid_solution_can_be_validated_evaluated_and_exported(demo_instance, demo_solution):
    validation = SolutionValidator().validate(demo_instance, demo_solution)
    assert validation.valid
    evaluation = SolutionEvaluator().evaluate(demo_instance, demo_solution)
    assert len(evaluation.as_vector()) == 5
    payload = json.loads(export_solution_json(demo_solution))
    assert payload["instance_id"] == demo_instance.instance_id
    assert len(payload["sessions"]) == len(demo_solution)
