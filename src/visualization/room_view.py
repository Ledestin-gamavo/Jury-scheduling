"""Vue d'occupation d'une salle de soutenance."""

from __future__ import annotations

from typing import Any

from core.instance import Instance
from core.solution import Solution

__all__ = ["room_sessions", "build_room_view"]


def room_sessions(instance: Instance, solution: Solution, room_id: str) -> list[Any]:
    """Retourne les finales affectées à une salle, triées chronologiquement."""
    if room_id not in instance.room_ids:
        raise ValueError(f"Salle inconnue : {room_id!r}")
    return sorted((s for s in solution if s.room_id == room_id), key=lambda s: s.sort_key)


def build_room_view(instance: Instance, solution: Solution, room_id: str) -> Any:
    """Construit une figure d'occupation de salle."""
    import matplotlib.pyplot as plt
    sessions = room_sessions(instance, solution, room_id)
    fig, ax = plt.subplots(figsize=(9, max(2.5, len(sessions) * 0.45)))
    for index, session in enumerate(sessions):
        ax.barh(index, 1, left=session.day * instance.slots_per_day + session.slot,
                color="tab:orange")
        ax.text(session.day * instance.slots_per_day + session.slot + 0.5, index,
                session.student_id, ha="center", va="center", fontsize=8)
    ax.set_yticks(range(len(sessions)), [f"J{s.day} C{s.slot}" for s in sessions])
    ax.set_title(f"Occupation — {room_id}")
    ax.set_xlabel("Créneau global")
    ax.grid(axis="x", alpha=0.25)
    fig.tight_layout()
    return fig
