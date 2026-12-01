"""Orchestration du solveur CP-SAT pour la planification des soutenances."""

from __future__ import annotations

import math
import time
from dataclasses import dataclass
from enum import Enum
from typing import Any

from ortools.sat.python import cp_model

from core.instance import Instance
from core.session import Session
from core.solution import Solution
from metrics import EvaluationResult, SolutionEvaluator
from validation import SolutionValidator, ValidationResult

from .cpsat_config import CPSATConfig
from .budget import ModelBuildTimeout
from .model import CPSATModel, build_model
from .warm_start import WarmStartResult, add_warm_start
from .constraints import missing_requirements
from .variables import Candidate

__all__ = ["CPSATConfig", "CPSATStatus", "CPSATReport", "CPSATSolver"]

_METRIC_NAMES = (
	"teacher_presence_days",
	"teacher_idle_slots",
	"teacher_load_range",
	"supervisor_group_breaks",
	"distinct_jury_pairs",
)

_MIN_SOLVE_SECONDS = 0.1
"""Temps minimal laissé à CP-SAT même si la construction a épuisé le budget."""


@dataclass(frozen=True)
class CPSATConfig:
	"""Paramètres du solveur CP-SAT.

	Les poids suivent l'ordre des cinq métriques du contrat. Des poids entiers
	sont requis par CP-SAT ; les valeurs par défaut les traitent à égalité.

	``time_limit_seconds`` est un budget **total** : le temps de construction
	du modèle est déduit du temps accordé à la résolution.

	``num_search_workers`` est le nombre de processus de recherche parallèles
	(paramètre ``num_workers`` d'OR-Tools). Avec plus d'un processus, deux
	exécutions avec la même graine peuvent donner des solutions différentes
	lorsque la limite de temps est atteinte ; utiliser 1 pour un résultat
	strictement reproductible.
	"""

	time_limit_seconds: float = 60.0
	random_seed: int = 0
	num_search_workers: int = 8
	weights: tuple[int, int, int, int, int] = (1, 1, 1, 1, 1)

	def __post_init__(self) -> None:
		limit = self.time_limit_seconds
		if (
			isinstance(limit, bool)
			or not isinstance(limit, (int, float))
			or not math.isfinite(limit)
			or limit <= 0
		):
			raise ValueError("time_limit_seconds doit être un nombre fini > 0")
		if isinstance(self.random_seed, bool) or not isinstance(self.random_seed, int):
			raise ValueError("random_seed doit être un entier")
		if (
			isinstance(self.num_search_workers, bool)
			or not isinstance(self.num_search_workers, int)
			or self.num_search_workers < 1
		):
			raise ValueError("num_search_workers doit être un entier >= 1")
		weights = tuple(self.weights)
		if len(weights) != len(_METRIC_NAMES) or any(
			isinstance(weight, bool) or not isinstance(weight, int) or weight < 0
			for weight in weights
		):
			raise ValueError("weights doit contenir cinq entiers positifs ou nuls")
		object.__setattr__(self, "weights", weights)


class CPSATStatus(str, Enum):
	OPTIMAL = "optimal"
	FEASIBLE = "feasible"
	INFEASIBLE = "infeasible"
	UNKNOWN = "unknown"
	MODEL_INVALID = "model_invalid"
	INVALID_INSTANCE = "invalid_instance"
	INVALID = "invalid"

	def __str__(self) -> str:
		return self.value


@dataclass(frozen=True)
class CPSATReport:
	solution: Solution
	status: CPSATStatus
	validation: ValidationResult | None
	evaluation: EvaluationResult | None
	elapsed_seconds: float
	config: CPSATConfig
	messages: tuple[str, ...] = ()
	objective_value: float | None = None
	best_bound: float | None = None

	@property
	def valid(self) -> bool:
		return self.validation is not None and self.validation.valid

	@property
	def gap(self) -> float | None:
		"""Écart relatif entre la meilleure solution et la borne inférieure."""
		if self.objective_value is None or self.best_bound is None:
			return None
		if self.objective_value == 0:
			return 0.0
		return abs(self.objective_value - self.best_bound) / abs(self.objective_value)

	def as_dict(self) -> dict[str, Any]:
		row: dict[str, Any] = {
			"instance_id": self.solution.instance_id,
			"solver": CPSATSolver.name,
			"status": self.status.value,
			"valid": self.valid,
			"num_sessions": len(self.solution),
			"num_errors": self.validation.error_count if self.validation else None,
			"elapsed_seconds": self.elapsed_seconds,
			"random_seed": self.config.random_seed,
			"objective_value": self.objective_value,
			"best_bound": self.best_bound,
			"gap": self.gap,
		}
		if self.evaluation is not None:
			row.update(self.evaluation.as_dict())
		return row


_STATUS_BY_CODE = {
	cp_model.OPTIMAL: CPSATStatus.OPTIMAL,
	cp_model.FEASIBLE: CPSATStatus.FEASIBLE,
	cp_model.INFEASIBLE: CPSATStatus.INFEASIBLE,
	cp_model.MODEL_INVALID: CPSATStatus.MODEL_INVALID,
	cp_model.UNKNOWN: CPSATStatus.UNKNOWN,
}


class CPSATSolver:
	"""Construit, exécute et valide un modèle CP-SAT complet."""

	name = "cpsat"

	def __init__(self, config: CPSATConfig | None = None) -> None:
		self._config = config if config is not None else CPSATConfig()
		self._validator = SolutionValidator(check_instance=False)
		self._evaluator = SolutionEvaluator()

	@property
	def config(self) -> CPSATConfig:
		return self._config

	def solve(self, instance: Instance, *, warm_start: Solution | None = None) -> Solution:
		return self.solve_with_report(instance, warm_start=warm_start).solution

	def solve_with_report(
		self, instance: Instance, *, warm_start: Solution | None = None
	) -> CPSATReport:
		started = time.perf_counter()
		solution = Solution(instance_id=instance.instance_id)

		def report(
			status: CPSATStatus,
			messages: tuple[str, ...],
			*,
			validation: ValidationResult | None = None,
			evaluation: EvaluationResult | None = None,
			objective_value: float | None = None,
			best_bound: float | None = None,
		) -> CPSATReport:
			return CPSATReport(
				solution=solution,
				status=status,
				validation=validation,
				evaluation=evaluation,
				elapsed_seconds=time.perf_counter() - started,
				config=self._config,
				messages=messages,
				objective_value=objective_value,
				best_bound=best_bound,
			)

        deadline = (
            None
            if self._config.time_limit_seconds is None
            else started + self._config.time_limit_seconds
        )
        try:
            built = build_model(instance, self._config, deadline)
        except ModelBuildTimeout as exc:
            return CPSATReport(
                empty_solution, CPSATStatus.UNKNOWN, False, None, None,
                None, None, None, time.perf_counter() - started, None,
                self._config, WarmStartResult(False), (str(exc),),
            )
        warm_start = (
            add_warm_start(built.model, instance, built.variables, initial_solution)
            if self._config.use_warm_start else WarmStartResult(False, ("Warm start désactivé.",))
        )
        solver = cp_model.CpSolver()
        parameters = solver.parameters
        parameters.random_seed = self._config.random_seed
        parameters.num_search_workers = self._config.num_search_workers
        parameters.log_search_progress = self._config.log_search_progress
        if self._config.time_limit_seconds is not None:
            # Le budget couvre la construction du modèle : seul le reste va à la recherche.
            remaining = self._config.time_limit_seconds - (time.perf_counter() - started)
            if remaining <= 0:
                return CPSATReport(
                    empty_solution, CPSATStatus.UNKNOWN, False, None, None,
                    None, None, None, time.perf_counter() - started, None,
                    self._config, warm_start,
                    ("Budget épuisé pendant la construction du modèle.",),
                )
            parameters.max_time_in_seconds = remaining
        if self._config.relative_gap_limit is not None:
            parameters.relative_gap_limit = self._config.relative_gap_limit
        if self._config.max_memory_mb is not None:
            parameters.max_memory_in_mb = self._config.max_memory_mb

		structural_errors = instance.structural_errors()
		if structural_errors:
			return report(CPSATStatus.INVALID_INSTANCE, tuple(structural_errors[:10]))

		model, candidates = build_model(instance, self._config.weights)

		# Pré-contrôle : une séance sans aucune affectation admissible rend le
		# modèle infaisable ; on le signale avec un message précis.
		missing = missing_requirements(instance, candidates)
		if missing:
			return report(
				CPSATStatus.INFEASIBLE,
				tuple(
					f"Aucune affectation admissible pour l'étudiant {student_id!r} "
					f"(phase {phase.value})"
					for student_id, phase in missing[:10]
				),
			)

		if warm_start is not None and self._validator.validate(instance, warm_start).valid:
			self._add_hints(model, candidates, warm_start)

		solver = cp_model.CpSolver()
		remaining = self._config.time_limit_seconds - (time.perf_counter() - started)
		solver.parameters.max_time_in_seconds = max(_MIN_SOLVE_SECONDS, remaining)
		solver.parameters.random_seed = self._config.random_seed
		solver.parameters.num_workers = self._config.num_search_workers
		status_code = solver.Solve(model)
		status = _STATUS_BY_CODE.get(status_code, CPSATStatus.UNKNOWN)
		status_name = solver.StatusName(status_code)

		if status is CPSATStatus.MODEL_INVALID:
			return report(
				status,
				(status_name, "Modèle CP-SAT invalide : erreur de construction du modèle."),
			)
		if status not in (CPSATStatus.OPTIMAL, CPSATStatus.FEASIBLE):
			return report(status, (status_name,))

		objective_value = solver.ObjectiveValue()
		best_bound = solver.BestObjectiveBound()
		solution.extend(
			_session_from_candidate(candidate)
			for candidate in candidates
			if solver.BooleanValue(candidate.variable)
		)
		validation = self._validator.validate(instance, solution)
		if not validation.valid:
			return report(
				CPSATStatus.INVALID,
				("La solution CP-SAT a échoué à la validation.",),
				validation=validation,
				objective_value=objective_value,
				best_bound=best_bound,
			)
		return report(
			status,
			(status_name,),
			validation=validation,
			evaluation=self._evaluator.evaluate(instance, solution),
			objective_value=objective_value,
			best_bound=best_bound,
		)

	@staticmethod
	def _add_hints(
		model: cp_model.CpModel, candidates: list[Candidate], warm_start: Solution
	) -> None:
		"""Donne une valeur indicative (0 ou 1) à **toutes** les variables.

		Une indication complète permet à CP-SAT de repartir directement de la
		solution fournie, au lieu de devoir compléter une indication partielle.
		"""
		chosen = {
			(
				session.student_id,
				session.phase,
				session.president_id,
				session.examiner_id,
				session.day,
				session.slot,
				session.room_id,
			)
			for session in warm_start
		}
		for candidate in candidates:
			model.AddHint(candidate.variable, 1 if candidate.key in chosen else 0)


def _session_from_candidate(candidate: Candidate) -> Session:
	return Session(
		student_id=candidate.student_id,
		phase=candidate.phase,
		day=candidate.day,
		slot=candidate.slot,
		room_id=candidate.room_id,
		president_id=candidate.president_id,
		examiner_id=candidate.examiner_id,
	)