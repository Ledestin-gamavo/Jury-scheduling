"""Migration d'instances et de solutions 3.0 vers le contrat 4.0.

Le format 3.0 (encore lu par la plateforme de visualisation) diffère du 4.0
par la version et par le champ ``rooms[].capacity``, supprimé en 4.0. La
migration retire ce champ et met à jour la version. Elle ne modifie aucune
autre donnée. Un document déjà en 4.0 est recopié tel quel.

Usage typique : ``data/raw/instances_originales/`` → ``data/processed/instances_v4/``
(voir ``scripts/migrate_instances.py``).
"""

from __future__ import annotations

import copy
from typing import Any

__all__ = ["SUPPORTED_SOURCE_VERSIONS", "migrate_instance", "migrate_solution"]

SUPPORTED_SOURCE_VERSIONS: frozenset[str] = frozenset({"3.0", "4.0"})


def _check_version(document: dict[str, Any]) -> str:
    version = document.get("schema_version")
    if version not in SUPPORTED_SOURCE_VERSIONS:
        raise ValueError(
            f"schema_version {version!r} non pris en charge "
            f"(attendu : {sorted(SUPPORTED_SOURCE_VERSIONS)})"
        )
    return version


def migrate_instance(instance: dict[str, Any]) -> dict[str, Any]:
    """Retourne une copie 4.0 de l'instance (``capacity`` des salles retiré).

    Raises:
        ValueError: Version source non prise en charge.
    """
    _check_version(instance)
    migrated = copy.deepcopy(instance)
    migrated["schema_version"] = "4.0"
    migrated["rooms"] = [
        {k: v for k, v in room.items() if k != "capacity"} for room in instance.get("rooms", [])
    ]
    return migrated


def migrate_solution(solution: dict[str, Any]) -> dict[str, Any]:
    """Retourne une copie 4.0 de la solution (seule la version change).

    Raises:
        ValueError: Version source non prise en charge.
    """
    _check_version(solution)
    migrated = copy.deepcopy(solution)
    migrated["schema_version"] = "4.0"
    return migrated
