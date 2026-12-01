"""Campagne expérimentale conforme au protocole du sujet (section 5).

Pour chaque (instance, méthode, graine) :

1. lecture de l'instance (hors budget, chronométrée) ;
2. résolution sous un **budget mural commun** (60 s par défaut) qui couvre le
   pré-traitement, la construction du modèle, la solution initiale et la
   recherche ;
3. export du planning en JSON v4.0 (hors budget, chronométré) ;
4. validation du **fichier exporté** par le validateur officiel (hors budget,
   chronométrée) ; les métriques rapportées viennent de ce contrôle ;
5. écriture immédiate d'une ligne de journal (JSON Lines), y compris en cas
   d'échec, d'erreur ou de dépassement de budget.

Les méthodes sont enregistrées dans :data:`METHODS`. Chacune reçoit le budget
restant et retourne un :class:`MethodOutcome`.
"""

from __future__ import annotations

import ctypes
import json
import os
import platform
import subprocess
import sys
import time
import traceback
from collections.abc import Callable, Sequence
from dataclasses import asdict, dataclass, field
from importlib import metadata
from pathlib import Path
from typing import Any

from core.instance import Instance
from core.solution import Solution
from exporters import export_solution_json
from metrics.evaluate import METRIC_NAMES
from parsers import load_instance
from preprocessing import build_preprocessing
from validation import official_validate_files

from .result_logger import ResultLogger

__all__ = [
    "CampaignConfig",
    "MethodOutcome",
    "METHODS",
    "run_campaign",
    "environment_info",
]

BUDGET_TOLERANCE_SECONDS = 0.5
"""Tolérance de mesure avant de déclarer un dépassement de budget."""


@dataclass(frozen=True)
class CampaignConfig:
    """Paramètres figés d'une campagne.

    Attributes:
        methods: Méthodes à exécuter (clés de :data:`METHODS`).
        seeds: Graines ; le protocole impose 0, 1, 2, 3, 4.
        budget_seconds: Budget mural de résolution par exécution.
        threads: Limite de threads (CP-SAT) ; les heuristiques sont mono-thread.
        output_dir: Dossier racine des résultats.
        local_search_iterations: Itérations maximales de la recherche locale.
    """

    methods: tuple[str, ...] = ("greedy",)
    seeds: tuple[int, ...] = (0, 1, 2, 3, 4)
    budget_seconds: float = 60.0
    threads: int = 1
    output_dir: str = "results/campaign"
    local_search_iterations: int = 500

    def __post_init__(self) -> None:
        unknown = [m for m in self.methods if m not in METHODS]
        if unknown:
            raise ValueError(f"Méthodes inconnues : {unknown} (connues : {sorted(METHODS)})")
        if not self.seeds or any(
            isinstance(s, bool) or not isinstance(s, int) or s < 0 for s in self.seeds
        ):
            raise ValueError("seeds doit contenir des entiers >= 0")
        if self.budget_seconds <= 0 or self.threads < 1:
            raise ValueError("budget_seconds doit être > 0 et threads >= 1")


@dataclass
class MethodOutcome:
    """Résultat brut d'une méthode, avant export et validation officielle.

    Attributes:
        solution: Meilleur planning obtenu (éventuellement partiel ou vide).
        status: Statut d'arrêt natif de la méthode.
        construction_seconds: Pré-traitement et construction (modèle ou solution initiale).
        search_seconds: Temps de recherche ou d'amélioration.
        first_valid_seconds: Temps jusqu'à la première solution valide, si connu.
        details: Informations propres à la méthode (journalisées).
    """

    solution: Solution
    status: str
    construction_seconds: float
    search_seconds: float
    first_valid_seconds: float | None = None
    details: dict[str, Any] = field(default_factory=dict)


MethodFn = Callable[[Instance, int, float, CampaignConfig], MethodOutcome]


# ----------------------------------------------------------------------
# Méthodes
# ----------------------------------------------------------------------
def _run_greedy(
    instance: Instance, seed: int, budget: float, config: CampaignConfig
) -> MethodOutcome:
    """Référence : construction gloutonne (MRV) avec réparation bornée."""
    from solvers.greedy import GreedyConfig, GreedySolver

    started = time.perf_counter()
    context = build_preprocessing(instance, prune_unavailable_teachers=True)
    built = time.perf_counter()
    remaining = max(1e-3, budget - (built - started))
    report = GreedySolver(
        GreedyConfig(random_seed=seed, time_limit_seconds=remaining)
    ).solve_with_report(instance, context=context)
    ended = time.perf_counter()
    return MethodOutcome(
        solution=report.solution,
        status=report.status.value,
        construction_seconds=built - started,
        search_seconds=ended - built,
        first_valid_seconds=(ended - started) if report.valid else None,
        details={
            "unplaced_students": len(report.unplaced_students),
            "repair_iterations": report.repair_iterations,
        },
    )


def _run_local_search(
    instance: Instance, seed: int, budget: float, config: CampaignConfig
) -> MethodOutcome:
    """Greedy puis recherche locale, dans le même budget."""
    from solvers.greedy import GreedyConfig, GreedySolver
    from solvers.local_search import LocalSearchConfig, LocalSearchSolver

    started = time.perf_counter()
    context = build_preprocessing(instance, prune_unavailable_teachers=True)
    greedy = GreedySolver(
        GreedyConfig(random_seed=seed, time_limit_seconds=budget)
    ).solve_with_report(instance, context=context)
    built = time.perf_counter()
    if not greedy.valid:
        return MethodOutcome(
            greedy.solution, f"initial_{greedy.status.value}", built - started, 0.0
        )
    remaining = budget - (built - started)
    if remaining <= 0:
        return MethodOutcome(greedy.solution, "time_limit", built - started, 0.0, built - started)
    report = LocalSearchSolver(
        LocalSearchConfig(
            random_seed=seed,
            max_iterations=config.local_search_iterations,
            time_limit_seconds=remaining,
        )
    ).improve_with_report(instance, greedy.solution, context=context)
    ended = time.perf_counter()
    return MethodOutcome(
        solution=report.solution,
        status=report.status.value,
        construction_seconds=built - started,
        search_seconds=ended - built,
        first_valid_seconds=built - started,
    )


def _run_cpsat(
    instance: Instance, seed: int, budget: float, config: CampaignConfig
) -> MethodOutcome:
    """CP-SAT seul (sans solution initiale), budget construction comprise."""
    from solvers.cpsat import CPSATConfig, CPSATSolver

    started = time.perf_counter()
    report = CPSATSolver(
        CPSATConfig(
            random_seed=seed,
            time_limit_seconds=budget,
            num_search_workers=config.threads,
            use_warm_start=False,
        )
    ).solve_with_report(instance)
    ended = time.perf_counter()
    search = report.statistics.wall_time_seconds if report.statistics else 0.0
    return MethodOutcome(
        solution=report.solution,
        status=report.status.value,
        construction_seconds=max(0.0, (ended - started) - search),
        search_seconds=search,
        details={
            "objective": report.objective_value,
            "bound": report.best_objective_bound,
            "gap": report.relative_gap,
        },
    )


HYBRID_LOCAL_SEARCH_SHARE = 0.2
"""Part du budget restant après Greedy accordée à la recherche locale (le reste va à CP-SAT)."""

HYBRID_FINAL_MARGIN_SECONDS = 3.0
"""Temps réservé à la validation et à l'évaluation finales de l'hybride (grandes instances)."""


def _run_hybrid(
    instance: Instance, seed: int, budget: float, config: CampaignConfig
) -> MethodOutcome:
    """Greedy → recherche locale → CP-SAT (warm start), dans un seul budget.

    Si Greedy échoue, CP-SAT est lancé seul sur le budget restant au lieu
    d'abandonner : l'hybride n'est donc jamais moins faisable que CP-SAT.
    """
    from solvers.cpsat import CPSATConfig
    from solvers.greedy import GreedyConfig, GreedySolver
    from solvers.hybrid import HybridConfig, HybridSolver
    from solvers.local_search import LocalSearchConfig

    started = time.perf_counter()
    context = build_preprocessing(instance, prune_unavailable_teachers=True)
    greedy = GreedySolver(
        GreedyConfig(random_seed=seed, time_limit_seconds=budget)
    ).solve_with_report(instance, context=context)
    built = time.perf_counter()
    remaining = budget - (built - started)
    if remaining <= 0:
        status = "time_limit" if greedy.valid else f"initial_{greedy.status.value}"
        return MethodOutcome(greedy.solution, status, built - started, 0.0)
    if not greedy.valid:
        fallback = _run_cpsat(instance, seed, remaining, config)
        return MethodOutcome(
            fallback.solution,
            f"cpsat_fallback_{fallback.status}",
            built - started + fallback.construction_seconds,
            fallback.search_seconds,
            details={"selected_stage": "cpsat_fallback", **fallback.details},
        )
    search = max(2e-3, remaining - HYBRID_FINAL_MARGIN_SECONDS)
    local_limit = search * HYBRID_LOCAL_SEARCH_SHARE
    report = HybridSolver(
        HybridConfig(
            run_greedy=False,
            local_search_time_limit=local_limit,
            cpsat_time_limit=search - local_limit,
            local_search_config=LocalSearchConfig(
                random_seed=seed, max_iterations=config.local_search_iterations
            ),
            cpsat_config=CPSATConfig(random_seed=seed, num_search_workers=config.threads),
        )
    ).solve_with_report(instance, initial_solution=greedy.solution)
    ended = time.perf_counter()
    return MethodOutcome(
        solution=report.solution,
        status=report.status.value,
        construction_seconds=built - started,
        search_seconds=ended - built,
        first_valid_seconds=built - started,
        details={
            "selected_stage": report.statistics.selected_stage,
            "cpsat_status": report.statistics.cpsat_status,
            "gap": report.statistics.cpsat_relative_gap,
        },
    )


FINAL_MARGIN_SECONDS = 2.0
"""Temps réservé, dans le budget, à la validation finale d'une métaheuristique."""


def _run_annealing(
    instance: Instance, seed: int, budget: float, config: CampaignConfig
) -> MethodOutcome:
    """Greedy puis recuit simulé sur tout le budget restant."""
    from solvers.annealing import AnnealingConfig, AnnealingSolver
    from solvers.greedy import GreedyConfig, GreedySolver

    started = time.perf_counter()
    context = build_preprocessing(instance, prune_unavailable_teachers=True)
    greedy = GreedySolver(
        GreedyConfig(random_seed=seed, time_limit_seconds=budget)
    ).solve_with_report(instance, context=context)
    built = time.perf_counter()
    if not greedy.valid:
        return MethodOutcome(
            greedy.solution, f"initial_{greedy.status.value}", built - started, 0.0
        )
    remaining = budget - (built - started) - FINAL_MARGIN_SECONDS
    if remaining <= 0:
        return MethodOutcome(greedy.solution, "time_limit", built - started, 0.0, built - started)
    report = AnnealingSolver(
        AnnealingConfig(random_seed=seed, time_limit_seconds=remaining)
    ).improve_with_report(instance, greedy.solution, context=context)
    ended = time.perf_counter()
    return MethodOutcome(
        solution=report.solution,
        status=report.status.value,
        construction_seconds=built - started,
        search_seconds=ended - built,
        first_valid_seconds=built - started,
        details={
            "accepted": report.accepted,
            "accepted_worse": report.accepted_worse,
            "new_best": report.new_best,
            "restarts": report.restarts,
        },
    )


METHODS: dict[str, MethodFn] = {
    "greedy": _run_greedy,
    "local_search": _run_local_search,
    "cpsat": _run_cpsat,
    "hybrid": _run_hybrid,
    "annealing": _run_annealing,
}
"""Registre des méthodes comparables sous le même protocole."""


# ----------------------------------------------------------------------
# Environnement
# ----------------------------------------------------------------------
def _total_memory_gb() -> float | None:
    """Mémoire physique totale (Go), sans dépendance externe."""
    try:
        if sys.platform == "win32":

            class _MemoryStatus(ctypes.Structure):
                _fields_ = [
                    ("dwLength", ctypes.c_ulong),
                    ("dwMemoryLoad", ctypes.c_ulong),
                    ("ullTotalPhys", ctypes.c_ulonglong),
                    ("ullAvailPhys", ctypes.c_ulonglong),
                    ("ullTotalPageFile", ctypes.c_ulonglong),
                    ("ullAvailPageFile", ctypes.c_ulonglong),
                    ("ullTotalVirtual", ctypes.c_ulonglong),
                    ("ullAvailVirtual", ctypes.c_ulonglong),
                    ("sullAvailExtendedVirtual", ctypes.c_ulonglong),
                ]

            status = _MemoryStatus()
            status.dwLength = ctypes.sizeof(_MemoryStatus)
            ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(status))  # type: ignore[attr-defined]
            return round(status.ullTotalPhys / 2**30, 2)
        return round(os.sysconf("SC_PAGE_SIZE") * os.sysconf("SC_PHYS_PAGES") / 2**30, 2)
    except (AttributeError, OSError, ValueError):
        return None


def _git(*args: str) -> str | None:
    try:
        return subprocess.run(
            ["git", *args], capture_output=True, text=True, check=True, timeout=10
        ).stdout.strip()
    except (OSError, subprocess.SubprocessError):
        return None


def environment_info(config: CampaignConfig) -> dict[str, Any]:
    """Machine, système, versions et paramètres déclarés avec les résultats."""
    versions = {}
    for package in ("ortools", "numpy", "pandas", "matplotlib", "pytest"):
        try:
            versions[package] = metadata.version(package)
        except metadata.PackageNotFoundError:
            versions[package] = None
    return {
        "processor": platform.processor() or platform.machine(),
        "logical_cpus": os.cpu_count(),
        "memory_gb": _total_memory_gb(),
        "system": platform.platform(),
        "python": sys.version.split()[0],
        "dependencies": versions,
        "threads": config.threads,
        "git_commit": _git("rev-parse", "HEAD"),
        "git_dirty": bool(_git("status", "--porcelain")),
        "command": " ".join(sys.argv),
        "config": asdict(config),
    }


# ----------------------------------------------------------------------
# Exécution
# ----------------------------------------------------------------------
def _size_group(instance_id: str) -> str:
    """Groupe de taille déduit du préfixe de l'identifiant (``small_01`` → ``small``)."""
    return instance_id.split("_", 1)[0]


def _run_one(
    instance_path: Path,
    instance: Instance,
    load_seconds: float,
    method: str,
    seed: int,
    config: CampaignConfig,
    out: Path,
) -> dict[str, Any]:
    """Exécute une méthode sur une instance pour une graine et retourne la ligne de journal."""
    stem = f"{instance.instance_id}__{method}__seed{seed}"
    row: dict[str, Any] = {
        "instance_id": instance.instance_id,
        "size_group": _size_group(instance.instance_id),
        "method": method,
        "seed": seed,
        "budget_seconds": config.budget_seconds,
        "load_seconds": round(load_seconds, 6),
    }
    try:
        started = time.perf_counter()
        outcome = METHODS[method](instance, seed, config.budget_seconds, config)
        solve_seconds = time.perf_counter() - started
        within = solve_seconds <= config.budget_seconds + BUDGET_TOLERANCE_SECONDS
        row.update(
            {
                "solver_status": outcome.status,
                "construction_seconds": round(outcome.construction_seconds, 6),
                "search_seconds": round(outcome.search_seconds, 6),
                "solve_seconds": round(solve_seconds, 6),
                "time_to_first_valid_seconds": (
                    None
                    if outcome.first_valid_seconds is None
                    else round(outcome.first_valid_seconds, 6)
                ),
                "within_budget": within,
                "num_sessions": len(outcome.solution),
                **{f"detail_{k}": v for k, v in outcome.details.items()},
            }
        )

        t0 = time.perf_counter()
        solution_file = out / "solutions" / method / f"{stem}.json"
        export_solution_json(outcome.solution, solution_file)
        row["export_seconds"] = round(time.perf_counter() - t0, 6)

        t0 = time.perf_counter()
        verdict = official_validate_files(instance_path, solution_file)
        row["validation_seconds"] = round(time.perf_counter() - t0, 6)
        validation_file = out / "validation" / method / f"{stem}.json"
        validation_file.parent.mkdir(parents=True, exist_ok=True)
        validation_file.write_text(
            json.dumps(verdict, ensure_ascii=False, indent=1) + "\n", encoding="utf-8"
        )

        valid = bool(verdict["valid"]) and within
        row.update(
            {
                "official_valid": bool(verdict["valid"]),
                "valid": valid,
                "num_errors": len(verdict["errors"]),
                "stop_status": (
                    "valid"
                    if valid
                    else "time_limit_exceeded"
                    if not within
                    else "no_valid_solution"
                ),
                "solution_file": solution_file.as_posix(),
                "validation_file": validation_file.as_posix(),
            }
        )
        metrics = verdict.get("metrics") or {}
        for name in METRIC_NAMES:
            row[name] = metrics.get(name) if valid else None
        row["teacher_session_counts"] = (
            json.dumps(metrics.get("teacher_session_counts")) if valid else None
        )
    except Exception as exc:  # noqa: BLE001 - toute erreur doit rester visible dans le bilan
        row.update(
            {
                "stop_status": "error",
                "valid": False,
                "official_valid": False,
                "error": f"{type(exc).__name__}: {exc}",
                "traceback": traceback.format_exc(limit=5),
            }
        )
    return row


def run_campaign(
    instance_paths: Sequence[str | Path],
    config: CampaignConfig,
    *,
    progress: Callable[[dict[str, Any]], None] | None = None,
) -> list[dict[str, Any]]:
    """Exécute la campagne complète et écrit journaux, solutions et rapports.

    Sorties dans ``config.output_dir`` : ``runs.jsonl`` (écrit au fil de
    l'eau), ``runs.csv``, ``environment.json``, ``solutions/`` et ``validation/``.

    Returns:
        Les lignes de journal, une par exécution.
    """
    out = Path(config.output_dir)
    out.mkdir(parents=True, exist_ok=True)
    (out / "environment.json").write_text(
        json.dumps(environment_info(config), ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    journal = out / "runs.jsonl"
    journal.write_text("", encoding="utf-8")
    rows: list[dict[str, Any]] = []
    for path in map(Path, instance_paths):
        t0 = time.perf_counter()
        instance = load_instance(path)
        load_seconds = time.perf_counter() - t0
        for method in config.methods:
            for seed in config.seeds:
                row = _run_one(path, instance, load_seconds, method, seed, config, out)
                row["instance_file"] = path.as_posix()
                rows.append(row)
                with journal.open("a", encoding="utf-8") as stream:
                    stream.write(json.dumps(row, ensure_ascii=False, default=str) + "\n")
                if progress is not None:
                    progress(row)
        ResultLogger().write_csv(rows, out / "runs.csv")
    return rows
