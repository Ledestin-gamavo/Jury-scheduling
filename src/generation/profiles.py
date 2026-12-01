"""Profils de génération : tailles et variantes de difficulté.

Une instance est décrite par une **taille** (nombre d'étudiants) et une
**variante** (densité des disponibilités, marge sur les plafonds, nombre de
ressources). Les valeurs sont des choix de conception du générateur, pas des
règles du contrat v4.0.
"""

from __future__ import annotations

from dataclasses import dataclass

__all__ = ["SizeProfile", "VariantProfile", "SIZES", "VARIANTS", "DOMAIN_NAMES"]

DOMAIN_NAMES: tuple[str, ...] = (
    "IA",
    "Reseaux",
    "Genie_Logiciel",
    "Securite",
    "Data_Science",
    "Systemes_Embarques",
)
"""Noms de domaines utilisés, dans l'ordre."""


@dataclass(frozen=True)
class SizeProfile:
    """Paramètres liés à la taille.

    Attributes:
        name: Nom de la taille (préfixe des identifiants d'instance).
        schema_size: Valeur du champ ``size`` du contrat v4.0. Le contrat ne
            connaît que ``demo``, ``small``, ``medium`` et ``large`` : la
            taille ``stress`` est donc déclarée ``large``.
        min_students: Nombre minimal d'étudiants.
        max_students: Nombre maximal d'étudiants.
        domains: Nombre de domaines.
        rooms: Nombre de salles (variante équilibrée).
        slots_per_day: Créneaux par jour.
    """

    name: str
    schema_size: str
    min_students: int
    max_students: int
    domains: int
    rooms: int
    slots_per_day: int


@dataclass(frozen=True)
class VariantProfile:
    """Paramètres liés à la difficulté.

    Attributes:
        name: Nom de la variante.
        teacher_density: Probabilité qu'un créneau hors témoin soit disponible
            pour un enseignant.
        student_density: Idem pour un étudiant.
        room_density: Idem pour une salle (la première salle est toujours très
            disponible, la dernière toujours contrainte).
        cap_slack: Marge ajoutée au plafond journalier observé dans le témoin.
        eligible_rate: Proportion d'étudiants admissibles en finale.
        teacher_ratio: Enseignants par étudiant (avant le minimum fixe).
        room_factor: Multiplicateur du nombre de salles de la taille.
        rare_teacher_rate: Proportion d'enseignants « rares » (densité divisée par 3).
    """

    name: str
    teacher_density: float
    student_density: float
    room_density: float
    cap_slack: int
    eligible_rate: float
    teacher_ratio: float
    room_factor: float
    rare_teacher_rate: float


SIZES: dict[str, SizeProfile] = {
    "demo": SizeProfile("demo", "demo", 5, 5, 2, 2, 6),
    "small": SizeProfile("small", "small", 10, 20, 3, 2, 8),
    "medium": SizeProfile("medium", "medium", 30, 80, 4, 3, 8),
    "large": SizeProfile("large", "large", 100, 250, 5, 5, 10),
    "stress": SizeProfile("stress", "large", 301, 360, 6, 8, 10),
}

VARIANTS: dict[str, VariantProfile] = {
    # A. Facile : beaucoup de disponibilités et de marge.
    "easy": VariantProfile("easy", 0.85, 0.90, 0.90, 3, 0.80, 0.45, 1.5, 0.0),
    # B. Équilibrée.
    "balanced": VariantProfile("balanced", 0.60, 0.70, 0.70, 2, 0.80, 0.40, 1.0, 0.10),
    # C. Fortement contrainte.
    "constrained": VariantProfile("constrained", 0.35, 0.45, 0.45, 1, 0.85, 0.33, 0.8, 0.20),
    # D. Quasi impossible mais solvable : le témoin est presque la seule issue.
    "tight": VariantProfile("tight", 0.12, 0.20, 0.20, 0, 0.90, 0.30, 0.6, 0.30),
    # E. Benchmark : profil proche des instances du sujet.
    "benchmark": VariantProfile("benchmark", 0.55, 0.65, 0.60, 1, 0.85, 0.40, 1.0, 0.10),
}
