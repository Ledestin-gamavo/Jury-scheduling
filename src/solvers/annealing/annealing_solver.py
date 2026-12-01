"""Recuit simulé : :class:`AnnealingSolver`.

Entrée : une instance et une solution **valide** (par exemple celle de
Greedy). Sortie : la meilleure solution valide rencontrée, jamais pire que
l'entrée.

Pourquoi : la recherche locale n'accepte que des améliorations et s'arrête
dans un optimum local en quelques secondes, bien avant le budget de 60 s.
Le recuit accepte temporairement des dégradations pour en sortir.

Boucle (jusqu'à l'échéance) :

1. générer un échantillon de mouvements (voisinages de la recherche locale) ;
2. les parcourir dans un ordre aléatoire : le premier mouvement faisable
   accepté par Metropolis est appliqué, puis on régénère ;
3. mémoriser la meilleure solution ; après ``restart_after`` mouvements
   acceptés sans nouveau meilleur, repartir de la meilleure solution.

La faisabilité de chaque mouvement est exacte (``MoveOperator.is_feasible``,
mêmes règles que Greedy). La solution retournée est confirmée par
``SolutionValidator`` ; en cas de refus (anomalie), l'entrée est retournée.
"""

from __future__ import annotations

import math
import time
from dataclasses import dataclass
from enum import Enum
from random import Random
from typing import Any

from core.instance import Instance
from core.solution import Solution
from metrics import METRIC_NAMES, EvaluationResult, SolutionEvaluator
from preprocessing import PreprocessingContext, build_preprocessing
from solvers.greedy import GreedyConfig, ScheduleState, SessionBuilder
from solvers.local_search import LocalSearchConfig, MoveOperator, NeighborhoodGenerator
from validation import SolutionValidator, ValidationResult

from .annealing_config import AnnealingConfig

__all__ = ["SOLVER_NAME", "AnnealingStatus", "AnnealingReport", "AnnealingSolver"]

SOLVER_NAME = "annealing"


class AnnealingStatus(str, Enum):
    """Statut final du recuit."""

    IMPROVED = "improved"
    NO_IMPROVEMENT = "no_improvement"
    INVALID_INPUT = "invalid_input"
    REVERTED = "reverted"

    def __str__(self) -> str:
        return self.value


@dataclass(frozen=True)
class AnnealingReport:
    """Rapport du recuit simulé.

    Attributes:
        solution: Meilleure solution valide trouvée.
        status: Statut final.
        initial_evaluation: Évaluation de l'entrée (``None`` si invalide).
        final_evaluation: Évaluation de la solution retournée.
        validation: Validation de la solution retournée.
        initial_temperature: ``T0`` utilisé.
        iterations: Échantillons de mouvements générés.
        accepted: Mouvements acceptés (améliorants, neutres ou dégradants).
        accepted_worse: Mouvements dégradants acceptés.
        new_best: Nombre de fois où la meilleure solution a été améliorée.
        restarts: Retours à la meilleure solution.
        elapsed_seconds: Durée totale.
        messages: Diagnostics.
    """

    solution: Solution
    status: AnnealingStatus
    initial_evaluation: EvaluationResult | None
    final_evaluation: EvaluationResult | None
    validation: ValidationResult | None
    initial_temperature: float
    iterations: int
    accepted: int
    accepted_worse: int
    new_best: int
    restarts: int
    elapsed_seconds: float
    messages: tuple[str, ...] = ()

    @property
    def valid(self) -> bool:
        return self.validation is not None and self.validation.valid

    @property
    def gain(self) -> float:
        """``score initial - score final`` (0 si non évalué)."""
        if self.initial_evaluation is None or self.final_evaluation is None:
            return 0.0
        return self.initial_evaluation.total_score - self.final_evaluation.total_score

    def as_dict(self) -> dict[str, Any]:
        """Ligne plate pour les journaux de benchmark."""
        row: dict[str, Any] = {
            "instance_id": self.solution.instance_id,
            "solver": SOLVER_NAME,
            "status": self.status.value,
            "valid": self.valid,
            "num_sessions": len(self.solution),
            "gain": self.gain,
            "initial_temperature": self.initial_temperature,
            "iterations": self.iterations,
            "accepted": self.accepted,
            "accepted_worse": self.accepted_worse,
            "new_best": self.new_best,
            "restarts": self.restarts,
            "elapsed_seconds": self.elapsed_seconds,
        }
        if self.final_evaluation is not None:
            row.update(dict(zip(METRIC_NAMES, self.final_evaluation.as_vector())))
        return row


class AnnealingSolver:
    """Améliore une solution valide par recuit simulé, dans un budget de temps.

    Exemple ::

        report = AnnealingSolver(AnnealingConfig(time_limit_seconds=30)).improve_with_report(
            instance, greedy_solution
        )
    """

    name: str = SOLVER_NAME

    def __init__(self, config: AnnealingConfig | None = None) -> None:
        self._config = config if config is not None else AnnealingConfig()
        self._validator = SolutionValidator(check_instance=False)
        self._evaluator = SolutionEvaluator(weights=self._config.weights)

    @property
    def config(self) -> AnnealingConfig:
        return self._config

    def improve(
        self, instance: Instance, solution: Solution, *, context: PreprocessingContext | None = None
    ) -> Solution:
        """Retourne la meilleure solution trouvée (copie de l'entrée si elle est invalide)."""
        return self.improve_with_report(instance, solution, context=context).solution

    def improve_with_report(
        self, instance: Instance, solution: Solution, *, context: PreprocessingContext | None = None
    ) -> AnnealingReport:
        """Exécute le recuit et retourne le rapport détaillé."""
        started = time.perf_counter()
        deadline = started + self._config.time_limit_seconds
        validation = self._validator.validate(instance, solution)
        if not validation.valid:
            return self._report(
                solution.copy(), AnnealingStatus.INVALID_INPUT, None, None, validation,
                0.0, {}, started, tuple(validation.errors[:10]),
            )
        if context is None:
            context = build_preprocessing(instance, prune_unavailable_teachers=True)

        initial = self._evaluator.evaluate(instance, solution)
        best, best_eval, t0, counters = self._search(
            instance, solution, initial, context, started, deadline
        )

        final_validation = self._validator.validate(instance, best)
        messages: tuple[str, ...] = ()
        status = (
            AnnealingStatus.IMPROVED
            if best_eval.total_score < initial.total_score
            else AnnealingStatus.NO_IMPROVEMENT
        )
        if not final_validation.valid:
            messages = (
                "Anomalie : la meilleure solution est refusée par la validation ; "
                "l'entrée est retournée.",
                *final_validation.errors[:10],
            )
            best, best_eval, final_validation = solution.copy(), initial, validation
            status = AnnealingStatus.REVERTED
        return self._report(
            best, status, initial, best_eval, final_validation, t0, counters, started, messages
        )

    # ------------------------------------------------------------------
    def _search(
        self,
        instance: Instance,
        solution: Solution,
        initial: EvaluationResult,
        context: PreprocessingContext,
        started: float,
        deadline: float,
    ) -> tuple[Solution, EvaluationResult, float, dict[str, int]]:
        config = self._config
        rng = Random(config.random_seed)
        neighborhoods = LocalSearchConfig(
            random_seed=config.random_seed,
            max_moves_per_neighborhood=config.max_moves_per_neighborhood,
            max_alternatives_per_session=config.max_alternatives_per_session,
            validate_accepted_moves=False,
        )
        builder = SessionBuilder(context, GreedyConfig(random_seed=config.random_seed), rng)
        operator = MoveOperator(builder)
        generator = NeighborhoodGenerator(context, neighborhoods, rng)

        def fresh(start: Solution) -> tuple[Solution, ScheduleState]:
            work = start.copy()
            state = ScheduleState(instance, context.availability)
            for session in work.sessions:
                state.add(session)
            return work, state

        work, state = fresh(solution)
        current = initial
        best, best_eval = solution.copy(), initial
        counters = dict(iterations=0, accepted=0, accepted_worse=0, new_best=0, restarts=0)
        t0 = config.initial_temperature or self._calibrate(
            instance, work, state, operator, generator, initial
        )
        duration = max(1e-9, deadline - started)
        since_best = 0

        while time.perf_counter() < deadline:
            if config.max_iterations is not None and counters["accepted"] >= config.max_iterations:
                break
            counters["iterations"] += 1
            moves = generator.generate_moves(work.sessions, state)
            if not moves:
                break
            rng.shuffle(moves)
            temperature = config.temperature(t0, (time.perf_counter() - started) / duration)
            for move in moves:
                if time.perf_counter() >= deadline:
                    break
                if not operator.is_feasible(move, state):
                    continue
                operator.apply(move, work)
                evaluation = self._evaluator.evaluate(instance, work)
                delta = evaluation.total_score - current.total_score
                if delta <= 0 or rng.random() < math.exp(-delta / temperature):
                    operator.apply_to_state(move, state)
                    current = evaluation
                    counters["accepted"] += 1
                    counters["accepted_worse"] += delta > 0
                    since_best += 1
                    if current.total_score < best_eval.total_score:
                        best, best_eval = work.copy(), current
                        counters["new_best"] += 1
                        since_best = 0
                    break
                operator.undo(move, work)
            if config.restart_after is not None and since_best >= config.restart_after:
                work, state = fresh(best)
                current, since_best = best_eval, 0
                counters["restarts"] += 1
        return best, best_eval, t0, counters

    def _calibrate(
        self,
        instance: Instance,
        work: Solution,
        state: ScheduleState,
        operator: MoveOperator,
        generator: NeighborhoodGenerator,
        initial: EvaluationResult,
    ) -> float:
        """``T0`` tel qu'une dégradation moyenne soit acceptée avec ``initial_acceptance``."""
        worse: list[float] = []
        for move in generator.generate_moves(work.sessions, state)[:100]:
            if not operator.is_feasible(move, state):
                continue
            operator.apply(move, work)
            delta = self._evaluator.evaluate(instance, work).total_score - initial.total_score
            operator.undo(move, work)
            if delta > 0:
                worse.append(delta)
        mean = sum(worse) / len(worse) if worse else 1.0
        return -mean / math.log(self._config.initial_acceptance)

    @staticmethod
    def _report(
        solution: Solution,
        status: AnnealingStatus,
        initial: EvaluationResult | None,
        final: EvaluationResult | None,
        validation: ValidationResult | None,
        t0: float,
        counters: dict[str, int],
        started: float,
        messages: tuple[str, ...],
    ) -> AnnealingReport:
        return AnnealingReport(
            solution=solution,
            status=status,
            initial_evaluation=initial,
            final_evaluation=final,
            validation=validation,
            initial_temperature=t0,
            iterations=counters.get("iterations", 0),
            accepted=counters.get("accepted", 0),
            accepted_worse=counters.get("accepted_worse", 0),
            new_best=counters.get("new_best", 0),
            restarts=counters.get("restarts", 0),
            elapsed_seconds=time.perf_counter() - started,
            messages=messages,
        )
