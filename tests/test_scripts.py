"""Tests des scripts CLI et de la migration 3.0 → 4.0."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pytest

from exporters import to_visualizer_instance, to_visualizer_solution
from generation import generate_instance
from preprocessing.instance_migrator import migrate_instance, migrate_solution

ROOT = Path(__file__).resolve().parents[1]


def _run(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, *args],
        cwd=ROOT,
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=False,
        env={"PYTHONIOENCODING": "utf-8", **__import__("os").environ},
    )


def test_migration_is_the_inverse_of_the_visualizer_conversion() -> None:
    g = generate_instance("small", "easy", seed=1)
    assert migrate_instance(to_visualizer_instance(g.instance)) == g.instance
    assert migrate_solution(to_visualizer_solution(g.witness)) == g.witness
    with pytest.raises(ValueError):
        migrate_instance({**g.instance, "schema_version": "2.0"})


def test_migrate_instances_script(tmp_path: Path) -> None:
    source, target = tmp_path / "v3", tmp_path / "v4"
    source.mkdir()
    g = generate_instance("demo", "easy", seed=2)
    (source / "demo.json").write_text(
        json.dumps(to_visualizer_instance(g.instance)), encoding="utf-8"
    )
    result = _run("scripts/migrate_instances.py", str(source), str(target))
    assert result.returncode == 0, result.stdout + result.stderr
    assert json.loads((target / "demo.json").read_text(encoding="utf-8")) == g.instance


def test_validate_solution_script_exit_codes(tmp_path: Path) -> None:
    g = generate_instance("small", "balanced", seed=3)
    inst, ok, bad = tmp_path / "i.json", tmp_path / "ok.json", tmp_path / "bad.json"
    inst.write_text(json.dumps(g.instance), encoding="utf-8")
    ok.write_text(json.dumps(g.witness), encoding="utf-8")
    broken = {**g.witness, "sessions": g.witness["sessions"][1:]}
    bad.write_text(json.dumps(broken), encoding="utf-8")
    valid = _run("scripts/validate_solution.py", str(inst), str(ok))
    assert valid.returncode == 0 and "VALIDE" in valid.stdout and "Vecteur" in valid.stdout
    invalid = _run("scripts/validate_solution.py", str(inst), str(bad))
    assert invalid.returncode == 1 and "INVALIDE" in invalid.stdout


def test_campaign_then_report_scripts(tmp_path: Path) -> None:
    out = tmp_path / "campaign"
    run = _run(
        "scripts/run_benchmarks.py",
        "examples/demo_instance.json",
        "--seeds",
        "0",
        "--budget",
        "10",
        "--output",
        str(out),
    )
    assert run.returncode == 0, run.stdout + run.stderr
    (out / "report.md").unlink()
    report = _run("scripts/generate_report.py", str(out))
    assert report.returncode == 0, report.stderr
    assert "Faisabilité" in (out / "report.md").read_text(encoding="utf-8")
