"""Export tabulaire des séances de solution."""

from __future__ import annotations

import csv
import io
from pathlib import Path
from typing import TextIO

from core.solution import Solution

__all__ = ["CSV_COLUMNS", "export_solution_csv"]

CSV_COLUMNS: tuple[str, ...] = (
    "schema_version", "instance_id", "student_id", "phase", "day", "slot",
    "room_id", "president_id", "examiner_id",
)


def _write_csv(solution: Solution, stream: TextIO) -> None:
    """Écrit l'en-tête et les séances triées dans un flux texte."""
    writer = csv.DictWriter(stream, fieldnames=CSV_COLUMNS, lineterminator="\n")
    writer.writeheader()
    for session in solution.sorted_sessions():
        writer.writerow({
            "schema_version": "4.0",
            "instance_id": solution.instance_id,
            "student_id": session.student_id,
            "phase": session.phase.value,
            "day": session.day,
            "slot": session.slot,
            "room_id": "" if session.room_id is None else session.room_id,
            "president_id": session.president_id,
            "examiner_id": session.examiner_id,
        })


def export_solution_csv(
    solution: Solution,
    destination: str | Path | None = None,
) -> str:
    """Retourne un CSV UTF-8 et l'écrit éventuellement sur disque.

    ``room_id`` vide représente la valeur JSON ``null`` des pré-soutenances.
    Les colonnes conservent les noms et l'ordre du contrat v4.0.
    """
    buffer = io.StringIO(newline="")
    _write_csv(solution, buffer)
    content = buffer.getvalue()
    if destination is not None:
        path = Path(destination)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8", newline="")
    return content
