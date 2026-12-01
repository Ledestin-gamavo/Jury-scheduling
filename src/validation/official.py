"""Accès au validateur officiel ``references/validator.py``.

Le validateur officiel fait foi : c'est lui qui juge les **fichiers** exportés
(solutions) et qui fournit les métriques rapportées dans les résultats. Le
validateur interne (:mod:`validation.solution_validator`) sert pendant la
recherche, où il travaille sur des objets en mémoire.

Le module officiel est chargé une seule fois par son chemin, sans modifier
``sys.path``.
"""

from __future__ import annotations

import importlib.util
from functools import lru_cache
from pathlib import Path
from types import ModuleType
from typing import Any

__all__ = [
    "OFFICIAL_VALIDATOR_PATH",
    "official_validator",
    "official_validate",
    "official_validate_files",
    "official_validate_instance",
]

OFFICIAL_VALIDATOR_PATH = Path(__file__).resolve().parents[2] / "references" / "validator.py"
"""Chemin du validateur de référence fourni avec le sujet."""


@lru_cache(maxsize=1)
def official_validator() -> ModuleType:
    """Charge et retourne le module ``references/validator.py``."""
    spec = importlib.util.spec_from_file_location("official_validator", OFFICIAL_VALIDATOR_PATH)
    if spec is None or spec.loader is None:  # pragma: no cover - fichier absent
        raise ImportError(f"Validateur officiel introuvable : {OFFICIAL_VALIDATOR_PATH}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def official_validate_instance(instance: dict[str, Any]) -> list[str]:
    """Erreurs structurelles d'une instance (liste vide si conforme)."""
    return list(official_validator().validate_instance(instance))


def official_validate(instance: dict[str, Any], solution: dict[str, Any]) -> dict[str, Any]:
    """Valide une solution déjà chargée : ``{"valid", "errors", "metrics"}``."""
    return official_validator().validate_solution(instance, solution)


def official_validate_files(instance_path: str | Path, solution_path: str | Path) -> dict[str, Any]:
    """Valide les **fichiers** tels qu'écrits sur disque (lecture JSON stricte officielle)."""
    module = official_validator()
    instance = module.load_json(str(instance_path))
    solution = module.load_json(str(solution_path))
    return module.validate_solution(instance, solution)
