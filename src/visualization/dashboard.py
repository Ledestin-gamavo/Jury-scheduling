"""Tableau de bord synthétique des métriques d'une solution."""

from __future__ import annotations

from typing import Any

from core.instance import Instance
from core.solution import Solution
from metrics import SolutionEvaluator
from validation import SolutionValidator

__all__ = ["build_dashboard", "solution_dashboard_data"]


def solution_dashboard_data(instance: Instance, solution: Solution) -> dict[str, Any]:
    """Retourne les données de synthèse après validation officielle."""
    validation = SolutionValidator().validate(instance, solution)
    result: dict[str, Any] = {
        "instance_id": instance.instance_id,
        "valid": validation.valid,
        "errors": list(validation.errors),
        "num_students": len(instance.students),
        "num_sessions": len(solution),
        "sessions_by_phase": {
            "predefence": sum(s.phase.value == "predefence" for s in solution),
            "final": sum(s.phase.value == "final" for s in solution),
        },
    }
    if validation.valid:
        result["metrics"] = SolutionEvaluator().evaluate(instance, solution).as_dict()
    else:
        result["metrics"] = None
    return result


def build_dashboard(instance: Instance, solution: Solution) -> Any:
    """Construit un tableau de bord matplotlib léger (aucun serveur web)."""
    import matplotlib.pyplot as plt
    data = solution_dashboard_data(instance, solution)
    fig, axes = plt.subplots(1, 2, figsize=(11, 4))
    phases = data["sessions_by_phase"]
    axes[0].bar(list(phases), list(phases.values()))
    axes[0].set_title("Séances par phase")
    axes[0].set_ylabel("Nombre")
    metrics = data["metrics"]
    if metrics is not None:
        names = ("teacher_presence_days", "teacher_idle_slots", "teacher_load_range",
                 "supervisor_group_breaks", "distinct_jury_pairs")
        values = [metrics[name] for name in names]
        axes[1].bar(range(len(names)), values)
        axes[1].set_xticks(range(len(names)), [name.replace("_", "\n") for name in names],
                           rotation=0, fontsize=7)
        axes[1].set_title("Métriques (à minimiser)")
    else:
        axes[1].text(0.05, 0.5, "Solution invalide\n" + "\n".join(data["errors"][:5]))
        axes[1].set_axis_off()
    fig.suptitle(f"{instance.instance_id} — {'valide' if data['valid'] else 'invalide'}")
    fig.tight_layout()
    return fig
