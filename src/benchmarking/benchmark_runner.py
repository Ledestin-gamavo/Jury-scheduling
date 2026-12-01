"""Exécution reproductible des quatre stratégies de référence."""

from __future__ import annotations

import time
from math import isfinite
from dataclasses import dataclass, field
from typing import Any, Iterable, Mapping

from core.instance import Instance
from metrics import SolutionEvaluator
from validation import SolutionValidator

from .result_logger import ResultLogger

__all__ = ["BenchmarkConfig", "BenchmarkResult", "BenchmarkRunner"]


@dataclass(frozen=True)
class BenchmarkConfig:
    """Paramètres communs d'une campagne de benchmark.

    Attributes:
        repetitions: Nombre d'exécutions par méthode et instance.
        random_seeds: Graines utilisées ; elles cyclent si moins nombreuses
            que ``repetitions``.
        run_cpsat: Active CP-SAT, qui nécessite OR-Tools.
        cpsat_time_limit: Limite CP-SAT en secondes.
        local_search_iterations: Budget d'itérations de recherche locale.
        output_path: Chemin facultatif du journal CSV.
    """
    repetitions: int = 1
    random_seeds: tuple[int, ...] = (0,)
    run_cpsat: bool = True
    cpsat_time_limit: float = 30.0
    local_search_iterations: int = 250
    output_path: str | None = None

    def __post_init__(self) -> None:
        if isinstance(self.repetitions, bool) or not isinstance(self.repetitions, int) or self.repetitions < 1:
            raise ValueError("repetitions doit être un entier >= 1.")
        if not self.random_seeds or any(
            isinstance(seed, bool) or not isinstance(seed, int) or seed < 0
            for seed in self.random_seeds
        ):
            raise ValueError("random_seeds doit contenir des entiers >= 0.")
        if not isinstance(self.run_cpsat, bool):
            raise ValueError("run_cpsat doit être booléen.")
        if (isinstance(self.cpsat_time_limit, bool)
                or not isinstance(self.cpsat_time_limit, (int, float))
                or not isfinite(self.cpsat_time_limit) or self.cpsat_time_limit <= 0):
            raise ValueError("cpsat_time_limit doit être fini et strictement positif.")
        if (isinstance(self.local_search_iterations, bool)
                or not isinstance(self.local_search_iterations, int)
                or self.local_search_iterations < 0):
            raise ValueError("local_search_iterations doit être un entier >= 0.")


@dataclass(frozen=True)
class BenchmarkResult:
    """Résultat immuable d'une campagne de benchmark."""
    rows: tuple[dict[str, Any], ...]
    summary: tuple[dict[str, Any], ...]
    elapsed_seconds: float

    def as_dict(self) -> dict[str, Any]:
        """Retourne les résultats sous forme sérialisable."""
        return {"rows": list(self.rows), "summary": list(self.summary),
                "elapsed_seconds": self.elapsed_seconds}


class BenchmarkRunner:
    """Compare Greedy, Greedy + Local Search, CP-SAT et Hybrid.

    Une ligne est produite par méthode, instance et répétition. Les solutions
    invalides ne reçoivent volontairement aucune métrique.
    """
    def __init__(self, config: BenchmarkConfig | None = None) -> None:
        self.config = config or BenchmarkConfig()
        self._validator = SolutionValidator()
        self._evaluator = SolutionEvaluator()

    def run(self, instances: Instance | Iterable[Instance]) -> BenchmarkResult:
        """Exécute une campagne sur une instance ou un ensemble d'instances."""
        started = time.perf_counter()
        instance_list = [instances] if isinstance(instances, Instance) else list(instances)
        rows: list[dict[str, Any]] = []
        for instance in instance_list:
            for repetition in range(self.config.repetitions):
                seed = self.config.random_seeds[repetition % len(self.config.random_seeds)]
                rows.extend(self._run_one(instance, repetition, seed))
        summary = self._summarize(rows)
        result = BenchmarkResult(tuple(rows), tuple(summary), time.perf_counter() - started)
        if self.config.output_path:
            ResultLogger().write_csv(rows, self.config.output_path)
        return result

    def _run_one(self, instance: Instance, repetition: int, seed: int) -> list[dict[str, Any]]:
        """Exécute les méthodes pour une instance et une graine."""
        from solvers.greedy import GreedyConfig, GreedySolver
        from solvers.local_search import LocalSearchConfig, LocalSearchSolver
        from solvers.hybrid import HybridConfig, HybridSolver

        greedy_report = GreedySolver(GreedyConfig(random_seed=seed)).solve_with_report(instance)
        outputs: list[tuple[str, Any]] = [("greedy", greedy_report)]
        if greedy_report.valid:
            local_report = LocalSearchSolver(LocalSearchConfig(
                random_seed=seed, max_iterations=self.config.local_search_iterations
            )).improve_with_report(instance, greedy_report.solution)
            outputs.append(("greedy_local_search", local_report))
        else:
            outputs.append(("greedy_local_search", None))

        if self.config.run_cpsat:
            try:
                from solvers.cpsat import CPSATConfig, CPSATSolver
                cpsat_report = CPSATSolver(CPSATConfig(
                    random_seed=seed, time_limit_seconds=self.config.cpsat_time_limit
                )).solve_with_report(instance, greedy_report.solution if greedy_report.valid else None)
                outputs.append(("cpsat", cpsat_report))
            except ImportError as exc:
                raise RuntimeError("CP-SAT demandé mais OR-Tools n'est pas installé.") from exc
        else:
            outputs.append(("cpsat", None))

        hybrid_report = HybridSolver(HybridConfig(
            greedy_config=GreedyConfig(random_seed=seed),
            local_search_config=LocalSearchConfig(
                random_seed=seed, max_iterations=self.config.local_search_iterations
            ),
            run_cpsat=self.config.run_cpsat,
            cpsat_time_limit=self.config.cpsat_time_limit,
        )).solve_with_report(instance)
        outputs.append(("hybrid", hybrid_report))

        rows: list[dict[str, Any]] = []
        for method, report in outputs:
            if report is None:
                rows.append(self._empty_row(instance, method, repetition, seed, "not_run"))
                continue
            raw = report.as_dict()
            valid = bool(raw.get("valid", getattr(report, "valid", False)))
            solution = report.solution
            row: dict[str, Any] = {
                "instance_id": instance.instance_id, "method": method,
                "repetition": repetition, "random_seed": seed,
                "status": raw.get("status", "unknown"), "valid": valid,
                "num_sessions": len(solution),
                "elapsed_seconds": raw.get("elapsed_seconds", getattr(report, "elapsed_seconds", None)),
            }
            if valid:
                validation = self._validator.validate(instance, solution)
                if not validation.valid:
                    raise RuntimeError("Incohérence : rapport valide mais validateur officiel négatif.")
                row.update(self._evaluator.evaluate(instance, solution).as_dict())
            rows.append(row)
        return rows

    @staticmethod
    def _empty_row(instance: Instance, method: str, repetition: int, seed: int,
                   status: str) -> dict[str, Any]:
        """Construit une ligne explicite pour une méthode non exécutée."""
        return {"instance_id": instance.instance_id, "method": method,
                "repetition": repetition, "random_seed": seed, "status": status,
                "valid": False, "num_sessions": 0, "elapsed_seconds": None}

    @staticmethod
    def _summarize(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
        """Agrège les moyennes des temps et métriques des exécutions valides."""
        metrics = ("teacher_presence_days", "teacher_idle_slots", "teacher_load_range",
                   "supervisor_group_breaks", "distinct_jury_pairs")
        methods = sorted({str(row["method"]) for row in rows})
        summary: list[dict[str, Any]] = []
        for method in methods:
            group = [row for row in rows if row["method"] == method]
            valid = [row for row in group if row.get("valid")]
            item: dict[str, Any] = {
                "method": method, "runs": len(group), "valid_runs": len(valid),
                "valid_rate": len(valid) / len(group) if group else 0.0,
                "mean_elapsed_seconds": _mean([r["elapsed_seconds"] for r in group
                                               if r.get("elapsed_seconds") is not None]),
            }
            for metric in metrics:
                item[f"mean_{metric}"] = _mean([r[metric] for r in valid if metric in r])
            summary.append(item)
        return summary


def _mean(values: list[float]) -> float | None:
    """Calcule une moyenne, ou ``None`` si aucune observation n'existe."""
    return sum(values) / len(values) if values else None
