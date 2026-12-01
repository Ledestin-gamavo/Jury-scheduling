"""Conversion vers la plateforme (format 3.0) et accord avec le validateur officiel."""

from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path

import pytest

from exporters import to_visualizer_instance, to_visualizer_solution
from generation import generate_instance
from validation import official_validate

ROOT = Path(__file__).resolve().parents[1]
PAGE = ROOT / "tools" / "visualiseur" / "visualiseur.html"
ENGINE = ROOT / "scripts" / "visualizer_engine.cjs"


def test_conversion_changes_only_version_and_room_capacity() -> None:
    g = generate_instance("small", "balanced", seed=2)
    inst, sol = to_visualizer_instance(g.instance), to_visualizer_solution(g.witness)
    assert inst["schema_version"] == sol["schema_version"] == "3.0"
    assert all(r["capacity"] == 4 for r in inst["rooms"])
    assert sol["sessions"] == g.witness["sessions"]
    assert inst["students"] == g.instance["students"] and inst["teachers"] == g.instance["teachers"]
    assert g.instance["schema_version"] == "4.0"  # l'original n'est pas modifié


@pytest.mark.skipif(
    not PAGE.exists() or shutil.which("node") is None,
    reason="page de la plateforme (scripts/visualizer.py fetch) ou Node absents",
)
def test_platform_engine_agrees_with_official_validator(tmp_path: Path) -> None:
    g = generate_instance("small", "constrained", seed=6)
    inst_file, sol_file = tmp_path / "i.json", tmp_path / "s.json"
    inst_file.write_text(json.dumps(to_visualizer_instance(g.instance)), encoding="utf-8")
    sol_file.write_text(json.dumps(to_visualizer_solution(g.witness)), encoding="utf-8")
    run = subprocess.run(
        ["node", str(ENGINE), str(PAGE), str(inst_file), str(sol_file)],
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=True,
    )
    platform = json.loads(run.stdout)
    official = official_validate(g.instance, g.witness)
    assert platform["valid"] is official["valid"] is True
    for name in (
        "teacher_presence_days",
        "teacher_idle_slots",
        "teacher_load_range",
        "supervisor_group_breaks",
        "distinct_jury_pairs",
    ):
        assert platform["metrics"][name] == official["metrics"][name], name


@pytest.mark.skipif(
    not PAGE.exists() or shutil.which("node") is None,
    reason="page de la plateforme ou Node.js absent",
)
def test_pack_writes_platform_files_per_solver(tmp_path: Path) -> None:
    import sys

    from benchmarking import CampaignConfig, run_campaign

    sys.path.insert(0, str(ROOT / "scripts"))
    import visualizer

    campaign = tmp_path / "campaign"
    config = CampaignConfig(
        methods=("greedy", "local_search"), seeds=(0,), budget_seconds=10,
        output_dir=str(campaign),
    )
    run_campaign([ROOT / "examples" / "demo_instance.json"], config)
    out = tmp_path / "platform"
    assert visualizer.pack(campaign, out) == 0  # 0 = accord plateforme / officiel
    for method in config.methods:
        (solution,) = (out / "solutions" / method).glob("*.json")
        assert json.loads(solution.read_text(encoding="utf-8"))["schema_version"] == "3.0"
    assert "| local_search |" in (out / "INDEX.md").read_text(encoding="utf-8")
