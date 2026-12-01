"""Conversion v4.0 → format accepté par la plateforme en ligne.

La plateforme https://ratheil.info/outils/soutenances/ (visualiseur local,
sans envoi de données) attend encore le format **3.0**. Les deux formats ne
diffèrent que par :

* ``schema_version`` : ``"3.0"`` au lieu de ``"4.0"`` (instance et solution) ;
* ``rooms[].capacity`` : champ obligatoire en 3.0 (entier, au moins 4 places
  pour président, examinateur, rapporteur et étudiant), supprimé en 4.0.

La conversion n'altère aucune décision : jours, créneaux, salles et jurys sont
recopiés tels quels. Le validateur Python v4.0 reste la référence ; la
plateforme sert à la lecture visuelle des plannings.
"""

from __future__ import annotations

import copy
import json
from pathlib import Path
from typing import Any

__all__ = [
    "VISUALIZER_SCHEMA_VERSION",
    "VISUALIZER_ROOM_CAPACITY",
    "to_visualizer_instance",
    "to_visualizer_solution",
    "export_for_visualizer",
]

VISUALIZER_SCHEMA_VERSION = "3.0"
VISUALIZER_ROOM_CAPACITY = 4


def to_visualizer_instance(instance: dict[str, Any]) -> dict[str, Any]:
    """Copie de l'instance au format 3.0 (version et capacité des salles)."""
    converted = copy.deepcopy(instance)
    converted["schema_version"] = VISUALIZER_SCHEMA_VERSION
    converted["rooms"] = [
        {
            "id": r["id"],
            "capacity": VISUALIZER_ROOM_CAPACITY,
            "max_sessions_per_day": r["max_sessions_per_day"],
            "availability": r["availability"],
        }
        for r in instance["rooms"]
    ]
    return converted


def to_visualizer_solution(solution: dict[str, Any]) -> dict[str, Any]:
    """Copie de la solution au format 3.0 (seule la version change)."""
    converted = copy.deepcopy(solution)
    converted["schema_version"] = VISUALIZER_SCHEMA_VERSION
    return converted


def export_for_visualizer(
    instance_path: str | Path, solution_path: str | Path | None, output_dir: str | Path
) -> list[Path]:
    """Écrit ``<id>.instance.json`` et ``<id>.solution.json`` prêts à importer."""
    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)
    instance = json.loads(Path(instance_path).read_text(encoding="utf-8"))
    written = [out / f"{instance['instance_id']}.instance.json"]
    written[0].write_text(
        json.dumps(to_visualizer_instance(instance), ensure_ascii=False), encoding="utf-8"
    )
    if solution_path is not None:
        solution = json.loads(Path(solution_path).read_text(encoding="utf-8"))
        target = out / f"{Path(solution_path).stem}.solution.json"
        target.write_text(
            json.dumps(to_visualizer_solution(solution), ensure_ascii=False), encoding="utf-8"
        )
        written.append(target)
    return written
