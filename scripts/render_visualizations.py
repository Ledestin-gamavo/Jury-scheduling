"""Génère les figures d'une solution v4.0 validée."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import matplotlib  # noqa: E402

matplotlib.use("Agg")  # rendu sans affichage (fichiers PNG)

from parsers import load_instance, load_solution  # noqa: E402
from validation import SolutionValidator  # noqa: E402
from visualization import (  # noqa: E402
    build_dashboard,
    build_gantt,
    build_room_view,
    build_teacher_view,
)


def main() -> int:
    """Point d'entrée CLI des visualisations."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("instance", help="Fichier JSON d'instance.")
    parser.add_argument("solution", help="Fichier JSON de solution.")
    parser.add_argument("--output-dir", default="reports/figures")
    parser.add_argument("--teacher", action="append", default=[])
    parser.add_argument("--room", action="append", default=[])
    args = parser.parse_args()

    instance = load_instance(args.instance)
    solution = load_solution(args.solution, instance=instance)
    validation = SolutionValidator().validate(instance, solution)
    if not validation.valid:
        parser.error("Solution invalide : " + "; ".join(validation.errors[:5]))

    output = Path(args.output_dir)
    output.mkdir(parents=True, exist_ok=True)
    build_gantt(instance, solution).savefig(output / "gantt.png", bbox_inches="tight")
    build_dashboard(instance, solution).savefig(output / "dashboard.png", bbox_inches="tight")
    for teacher_id in args.teacher:
        build_teacher_view(instance, solution, teacher_id).savefig(
            output / f"teacher_{teacher_id}.png", bbox_inches="tight"
        )
    for room_id in args.room:
        build_room_view(instance, solution, room_id).savefig(
            output / f"room_{room_id}.png", bbox_inches="tight"
        )
    print(f"Figures enregistrées dans : {output.resolve()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
