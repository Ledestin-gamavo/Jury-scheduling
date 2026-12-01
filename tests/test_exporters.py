"""Tests des exports v4.0."""
import json

from exporters import export_solution_csv, export_solution_json, solution_to_dict


def test_json_export_matches_v40_contract(demo_solution):
    payload = json.loads(export_solution_json(demo_solution))
    assert set(payload) == {"schema_version", "instance_id", "sessions"}
    assert payload["schema_version"] == "4.0"
    assert set(payload["sessions"][0]) == {
        "student_id", "phase", "day", "slot", "room_id", "president_id", "examiner_id"
    }


def test_json_export_round_trip_file(demo_solution, tmp_path):
    target = tmp_path / "nested" / "solution.json"
    export_solution_json(demo_solution, target)
    assert json.loads(target.read_text(encoding="utf-8")) == solution_to_dict(demo_solution)


def test_csv_export_has_contract_columns(demo_solution):
    content = export_solution_csv(demo_solution)
    header = content.splitlines()[0].split(",")
    assert header == [
        "schema_version", "instance_id", "student_id", "phase", "day", "slot",
        "room_id", "president_id", "examiner_id"
    ]
    assert "predefence" in content



def test_json_export_is_accepted_by_reference_validator(demo_instance, demo_solution):
    import importlib.util
    import json
    from pathlib import Path

    from exporters import solution_to_dict

    validator_path = Path(__file__).resolve().parents[1] / "references" / "validator.py"
    spec = importlib.util.spec_from_file_location("jury_reference_validator", validator_path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    instance_path = Path(__file__).resolve().parents[1] / "examples" / "demo_instance.json"
    instance_data = json.loads(instance_path.read_text(encoding="utf-8"))
    result = module.validate_solution(instance_data, solution_to_dict(demo_solution))
    assert result["valid"], result["errors"]
