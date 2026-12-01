"""Recuit simulé sur les voisinages de la recherche locale.

Exemple ::

    from solvers.annealing import AnnealingConfig, AnnealingSolver

    report = AnnealingSolver(AnnealingConfig(time_limit_seconds=30)).improve_with_report(
        instance, greedy_solution
    )
"""

from __future__ import annotations

from .annealing_config import AnnealingConfig
from .annealing_solver import SOLVER_NAME, AnnealingReport, AnnealingSolver, AnnealingStatus

__all__ = [
    "SOLVER_NAME",
    "AnnealingConfig",
    "AnnealingReport",
    "AnnealingSolver",
    "AnnealingStatus",
]
