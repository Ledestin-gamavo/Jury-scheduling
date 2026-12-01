"""Échéance de construction du modèle CP-SAT.

Le budget de 60 s couvre la construction du modèle. Sur les grandes instances,
la représentation énumérée peut dépasser ce budget à elle seule : les étapes de
construction vérifient donc régulièrement l'échéance et s'interrompent avec
``ModelBuildTimeout`` plutôt que de dépasser le budget.
"""

from __future__ import annotations

import time

__all__ = ["ModelBuildTimeout", "check_deadline"]


class ModelBuildTimeout(RuntimeError):
    """Le budget est épuisé avant la fin de la construction du modèle."""


def check_deadline(deadline: float | None) -> None:
    """Lève ``ModelBuildTimeout`` si l'échéance (``time.perf_counter``) est dépassée."""
    if deadline is not None and time.perf_counter() >= deadline:
        raise ModelBuildTimeout("Budget épuisé pendant la construction du modèle.")
