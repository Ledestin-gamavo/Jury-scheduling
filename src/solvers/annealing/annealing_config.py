"""Configuration du recuit simulé : :class:`AnnealingConfig`.

Le recuit simulé reprend les cinq voisinages de la recherche locale, mais il
accepte aussi des mouvements **dégradants** avec la probabilité
``exp(-delta / T)`` (critère de Metropolis). La température ``T`` décroît
géométriquement avec le temps écoulé :

    T(t) = T0 · ratio^(t / durée)        avec ratio = final_temperature_ratio

Le refroidissement suit donc le budget : la recherche explore au début et
devient une descente pure à la fin, quelle que soit la durée accordée.

``initial_temperature = None`` (par défaut) calibre ``T0`` sur l'instance :
``T0`` est choisi pour qu'une dégradation moyenne soit acceptée avec la
probabilité ``initial_acceptance``.
"""

from __future__ import annotations

import math
from collections.abc import Mapping
from dataclasses import dataclass

__all__ = ["AnnealingConfig"]


def _positive(name: str, value: float | None, *, allow_none: bool = False) -> None:
    if value is None and allow_none:
        return
    if (
        isinstance(value, bool)
        or not isinstance(value, (int, float))
        or not math.isfinite(value)
        or value <= 0
    ):
        raise ValueError(f"{name} doit être un nombre fini > 0, reçu {value!r}")


@dataclass(frozen=True)
class AnnealingConfig:
    """Paramètres immuables du recuit simulé.

    Attributes:
        random_seed: Graine du générateur (voisinages et tirages de Metropolis).
        time_limit_seconds: Durée de la recherche ; elle fixe aussi le refroidissement.
        max_iterations: Nombre maximal de mouvements acceptés (``None`` : aucune limite).
        initial_temperature: ``T0`` ; ``None`` pour le calibrer automatiquement.
        initial_acceptance: Probabilité d'accepter une dégradation moyenne au
            départ (calibrage de ``T0``), dans ``]0, 1[``.
        final_temperature_ratio: ``T_fin / T0``, dans ``]0, 1[``.
        restart_after: Mouvements acceptés sans nouveau meilleur avant de repartir
            de la meilleure solution (``None`` : jamais).
        max_moves_per_neighborhood: Mouvements générés par voisinage et par tirage.
        max_alternatives_per_session: Alternatives essayées par séance.
        weights: Poids du ``total_score`` (``None`` : tous égaux à 1).
    """

    random_seed: int = 0
    time_limit_seconds: float = 60.0
    max_iterations: int | None = None
    initial_temperature: float | None = None
    initial_acceptance: float = 0.3
    final_temperature_ratio: float = 1e-3
    restart_after: int | None = 2000
    max_moves_per_neighborhood: int = 10
    max_alternatives_per_session: int = 4
    weights: Mapping[str, int | float] | None = None

    def __post_init__(self) -> None:
        if isinstance(self.random_seed, bool) or not isinstance(self.random_seed, int):
            raise ValueError(f"random_seed doit être un entier, reçu {self.random_seed!r}")
        _positive("time_limit_seconds", self.time_limit_seconds)
        _positive("initial_temperature", self.initial_temperature, allow_none=True)
        for name in ("initial_acceptance", "final_temperature_ratio"):
            value = getattr(self, name)
            _positive(name, value)
            if value >= 1:
                raise ValueError(f"{name} doit être dans ]0, 1[, reçu {value!r}")
        for name in (
            "max_iterations",
            "restart_after",
            "max_moves_per_neighborhood",
            "max_alternatives_per_session",
        ):
            value = getattr(self, name)
            if value is None and name in ("max_iterations", "restart_after"):
                continue
            if isinstance(value, bool) or not isinstance(value, int) or value < 1:
                raise ValueError(f"{name} doit être un entier >= 1, reçu {value!r}")

    def temperature(self, t0: float, progress: float) -> float:
        """Température à l'avancement ``progress`` (0 au départ, 1 à l'échéance)."""
        progress = min(1.0, max(0.0, progress))
        return t0 * self.final_temperature_ratio**progress
