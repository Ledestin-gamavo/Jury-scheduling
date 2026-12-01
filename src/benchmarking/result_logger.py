"""Persistance CSV et JSON Lines des résultats expérimentaux."""

from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Any, Iterable

__all__ = ["ResultLogger"]


class ResultLogger:
    """Écrit des résultats plats sans dépendance tabulaire obligatoire."""
    def write_csv(self, rows: Iterable[dict[str, Any]], destination: str | Path) -> Path:
        """Écrit les lignes dans un CSV UTF-8 avec union ordonnée des colonnes."""
        records = list(rows)
        path = Path(destination)
        path.parent.mkdir(parents=True, exist_ok=True)
        columns: list[str] = []
        for row in records:
            for key in row:
                if key not in columns:
                    columns.append(key)
        with path.open("w", encoding="utf-8", newline="") as stream:
            if columns:
                writer = csv.DictWriter(stream, fieldnames=columns, extrasaction="raise")
                writer.writeheader()
                writer.writerows(records)
        return path

    def write_jsonl(self, rows: Iterable[dict[str, Any]], destination: str | Path) -> Path:
        """Écrit une ligne JSON par observation."""
        path = Path(destination)
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("w", encoding="utf-8") as stream:
            for row in rows:
                stream.write(json.dumps(row, ensure_ascii=False, allow_nan=False) + "\n")
        return path

    def read_csv(self, source: str | Path) -> list[dict[str, str]]:
        """Relit un journal CSV sous forme de dictionnaires."""
        with Path(source).open("r", encoding="utf-8", newline="") as stream:
            return list(csv.DictReader(stream))
