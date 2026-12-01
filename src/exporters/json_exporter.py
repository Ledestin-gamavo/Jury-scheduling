"""Export JSON conforme au contrat de solution v4.0."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from core.solution import Solution

__all__ = ["solution_to_dict", "export_solution_json"]


def solution_to_dict(solution: Solution) -> dict[str, Any]:
    """Sérialise une solution sans ajouter de propriété au schéma v4.0.

    Les champs sont émis dans l'ordre du contrat et les séances sont triées
    de manière déterministe. Les valeurs nulles sont conservées pour les
    pré-soutenances, comme l'exige le schéma.
    """
    return {
        "schema_version": "4.0",
        "instance_id": solution.instance_id,
        "sessions": [
            {
                "student_id": session.student_id,
                "phase": session.phase.value,
                "day": session.day,
                "slot": session.slot,
                "room_id": session.room_id,
                "president_id": session.president_id,
                "examiner_id": session.examiner_id,
            }
            for session in solution.sorted_sessions()
        ],
    }


def export_solution_json(
    solution: Solution,
    destination: str | Path | None = None,
    *,
    indent: int = 2,
) -> str:
    """Retourne le JSON v4.0 et l'écrit si ``destination`` est fourni.

    Args:
        solution: Solution à exporter.
        destination: Chemin facultatif du fichier UTF-8.
        indent: Indentation JSON (entier positif ou ``None``).

    Returns:
        Le document JSON sérialisé.
    """
    if indent is not None and (isinstance(indent, bool) or indent < 0):
        raise ValueError("indent doit être un entier >= 0 ou None.")
    payload = json.dumps(
        solution_to_dict(solution),
        ensure_ascii=False,
        indent=indent,
        allow_nan=False,
    )
    if destination is not None:
        path = Path(destination)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(payload + "\n", encoding="utf-8")
    return payload
