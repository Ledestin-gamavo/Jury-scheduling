"""Vue individuelle de l'emploi du temps d'un enseignant."""

from __future__ import annotations

from typing import Any

from core.instance import Instance
from core.solution import Solution

__all__ = ["teacher_sessions", "build_teacher_view"]


def teacher_sessions(instance: Instance, solution: Solution, teacher_id: str) -> list[Any]:
    """Retourne les séances auxquelles l'enseignant participe, rapporteur inclus."""
    if teacher_id not in instance.teacher_ids:
        raise ValueError(f"Enseignant inconnu : {teacher_id!r}")
    return sorted(
        (session for session in solution
         if teacher_id in instance.attending_teacher_ids(session)),
        key=lambda session: session.sort_key,
    )


def build_teacher_view(instance: Instance, solution: Solution, teacher_id: str) -> Any:
    """Construit une figure simple de l'emploi du temps enseignant."""
    import matplotlib.pyplot as plt
    sessions = teacher_sessions(instance, solution, teacher_id)
    fig, ax = plt.subplots(figsize=(9, max(2.5, len(sessions) * 0.45)))
    for index, session in enumerate(sessions):
        ax.barh(index, 1, left=session.day * instance.slots_per_day + session.slot,
                color="tab:orange" if session.is_final else "tab:blue")
        ax.text(session.day * instance.slots_per_day + session.slot + 0.5, index,
                f"{session.student_id} ({session.phase.value})", ha="center", va="center", fontsize=8)
    ax.set_yticks(range(len(sessions)), [f"J{s.day} C{s.slot}" for s in sessions])
    ax.set_title(f"Emploi du temps — {teacher_id}")
    ax.set_xlabel("Créneau global")
    ax.grid(axis="x", alpha=0.25)
    fig.tight_layout()
    return fig
