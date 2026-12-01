"""Synthèse des performances et génération de rapports Markdown."""

from __future__ import annotations

from pathlib import Path
from typing import Any, Iterable

__all__ = ["PerformanceReport", "summarize_results"]


def summarize_results(rows: Iterable[dict[str, Any]]) -> list[dict[str, Any]]:
    """Agrège validité, durée et métriques par méthode."""
    records = list(rows)
    methods = sorted({str(row.get("method", row.get("solver", "unknown"))) for row in records})
    metric_names = ("teacher_presence_days", "teacher_idle_slots", "teacher_load_range",
                    "supervisor_group_breaks", "distinct_jury_pairs")
    result: list[dict[str, Any]] = []
    for method in methods:
        group = [r for r in records if str(r.get("method", r.get("solver", "unknown"))) == method]
        valid = [r for r in group if r.get("valid") is True or str(r.get("valid")).lower() == "true"]
        item: dict[str, Any] = {"method": method, "runs": len(group), "valid_runs": len(valid),
                                "valid_rate": len(valid) / len(group) if group else 0.0}
        durations = [float(r["elapsed_seconds"]) for r in group if r.get("elapsed_seconds") not in (None, "")]
        item["mean_elapsed_seconds"] = sum(durations) / len(durations) if durations else None
        for metric in metric_names:
            values = [float(r[metric]) for r in valid if r.get(metric) not in (None, "")]
            item[f"mean_{metric}"] = sum(values) / len(values) if values else None
        result.append(item)
    return result


class PerformanceReport:
    """Produit un rapport textuel reproductible à partir des lignes de benchmark."""
    def __init__(self, rows: Iterable[dict[str, Any]]) -> None:
        self.rows = tuple(dict(row) for row in rows)

    def summary(self) -> list[dict[str, Any]]:
        """Retourne les agrégats par méthode."""
        return summarize_results(self.rows)

    def to_markdown(self) -> str:
        """Construit un tableau Markdown, sans dépendance à pandas."""
        summary = self.summary()
        columns = ("method", "runs", "valid_runs", "valid_rate", "mean_elapsed_seconds",
                   "mean_teacher_presence_days", "mean_teacher_idle_slots",
                   "mean_teacher_load_range", "mean_supervisor_group_breaks",
                   "mean_distinct_jury_pairs")
        lines = ["# Rapport de performance", "",
                 "Les métriques sont moyennées uniquement sur les exécutions valides ; "
                 "la durée est moyennée sur toutes les exécutions.", "",
                 "| " + " | ".join(columns) + " |",
                 "| " + " | ".join("---" for _ in columns) + " |"]
        for row in summary:
            values = []
            for key in columns:
                value = row.get(key)
                values.append(f"{value:.4f}" if isinstance(value, float) else
                              "" if value is None else str(value))
            lines.append("| " + " | ".join(values) + " |")
        return "\n".join(lines) + "\n"

    def write_markdown(self, destination: str | Path) -> Path:
        """Écrit le rapport Markdown dans le chemin demandé."""
        path = Path(destination)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(self.to_markdown(), encoding="utf-8")
        return path
