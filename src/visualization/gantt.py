"""Diagramme de Gantt du planning (matplotlib facultatif)."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from core.instance import Instance
from core.solution import Solution

__all__ = ["build_gantt", "save_gantt"]


def build_gantt(instance: Instance, solution: Solution, *, title: str = "Planning des soutenances") -> Any:
    """Construit une figure Gantt par jour et ressource jury/salle."""
    try:
        import matplotlib.pyplot as plt
        from matplotlib.patches import Patch
    except ImportError as exc:
        raise RuntimeError("La visualisation nécessite matplotlib : pip install matplotlib.") from exc

    resources = sorted({f"{s.president_id}/{s.examiner_id}" for s in solution})
    if not resources:
        resources = ["Aucune séance"]
    fig, ax = plt.subplots(figsize=(max(9, instance.slots_per_day * 0.8), max(3, len(resources) * 0.55)))
    palette = {"predefence": "tab:blue", "final": "tab:orange"}
    y_index = {name: index for index, name in enumerate(resources)}
    for session in solution.sorted_sessions():
        resource = f"{session.president_id}/{session.examiner_id}"
        label = f"{session.student_id} · J{session.day} C{session.slot}"
        ax.barh(y_index[resource], 1, left=session.day * instance.slots_per_day + session.slot,
                height=0.62, color=palette[session.phase.value], edgecolor="black")
        ax.text(session.day * instance.slots_per_day + session.slot + 0.5,
                y_index[resource], label, ha="center", va="center", fontsize=7)
    ax.set_yticks(range(len(resources)), resources)
    ax.set_xlabel("Créneau global (jour × slots_per_day + créneau)")
    ax.set_title(title)
    ax.grid(axis="x", alpha=0.25)
    ax.legend(handles=[Patch(color=palette["predefence"], label="Pré-soutenance"),
                       Patch(color=palette["final"], label="Finale")], loc="best")
    fig.tight_layout()
    return fig


def save_gantt(instance: Instance, solution: Solution, destination: str | Path) -> Path:
    """Enregistre le diagramme Gantt au format déduit de l'extension."""
    path = Path(destination)
    path.parent.mkdir(parents=True, exist_ok=True)
    figure = build_gantt(instance, solution)
    figure.savefig(path, bbox_inches="tight")
    return path
