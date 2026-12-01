"""Générateur d'instances v4.0 solvables par construction.

Principe (« témoin planté ») :

1. tirer les personnes, domaines, rôles, encadrants et salles ;
2. construire un **planning témoin** complet sur un calendrier vierge, en
   respectant rôles, domaines, distinctions, non-chevauchements, continuité
   et plafonds nominaux ;
3. dériver les **disponibilités** : chaque créneau utilisé par le témoin est
   disponible, puis d'autres créneaux sont ajoutés au hasard selon la densité
   de la variante ;
4. fixer les **plafonds** à la charge journalière maximale du témoin, plus la
   marge de la variante.

Le témoin respecte donc toutes les contraintes dures de l'instance produite :
l'instance est solvable. Le témoin est rendu à part : il ne fait pas partie
de l'instance et ne doit pas guider les solveurs.

Le générateur respecte strictement le schéma v4.0 : aucun champ
supplémentaire (pas de nom d'enseignant, par exemple) et des rôles pris dans
``president`` / ``examiner`` (un enseignant « polyvalent » porte les deux).
"""

from __future__ import annotations

import math
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from random import Random
from typing import Any

from .profiles import DOMAIN_NAMES, SIZES, VARIANTS, SizeProfile, VariantProfile

__all__ = ["GeneratedInstance", "generate_instance"]

_NOMINAL_TEACHER_CAP = 4
"""Plafond journalier respecté par le témoin pour chaque enseignant."""
_MAX_ATTEMPTS = 40
"""Nombre maximal d'agrandissements de l'horizon avant abandon."""
_PAIRS_TRIED = 40
"""Nombre de binômes essayés par étudiant lors de la construction du témoin."""


@dataclass
class GeneratedInstance:
    """Résultat de génération.

    Attributes:
        instance: Instance au format JSON v4.0 (dictionnaire).
        witness: Planning témoin au format solution v4.0.
        stats: Statistiques descriptives et difficulté estimée.
    """

    instance: dict[str, Any]
    witness: dict[str, Any]
    stats: dict[str, Any] = field(default_factory=dict)


# ----------------------------------------------------------------------
# Personnes et ressources
# ----------------------------------------------------------------------
def _make_teachers(rng: Random, count: int, domains: list[str]) -> list[dict[str, Any]]:
    """Tire rôles et domaines ; garantit au moins 2 examinateurs par domaine."""
    teachers = []
    for index in range(count):
        draw = rng.random()
        if draw < 0.08:
            roles: list[str] = []  # encadrant uniquement
        elif draw < 0.30:
            roles = ["president"]
        elif draw < 0.50:
            roles = ["examiner"]
        else:
            roles = ["president", "examiner"]
        polyvalent = len(domains) > 1 and rng.random() < 0.4
        k = rng.randint(2, min(3, len(domains))) if polyvalent else 1
        teachers.append(
            {
                "id": f"teacher_{index + 1:03d}",
                "domains": sorted(rng.sample(domains, k)),
                "eligible_roles": roles,
            }
        )
    # Au moins 3 présidents au total.
    while sum("president" in t["eligible_roles"] for t in teachers) < 3:
        t = rng.choice([t for t in teachers if "president" not in t["eligible_roles"]])
        t["eligible_roles"] = sorted(set(t["eligible_roles"]) | {"president"})
    # Au moins 2 examinateurs par domaine.
    for domain in domains:
        while (
            sum(domain in t["domains"] and "examiner" in t["eligible_roles"] for t in teachers) < 2
        ):
            t = rng.choice(
                [
                    t
                    for t in teachers
                    if not (domain in t["domains"] and "examiner" in t["eligible_roles"])
                ]
            )
            t["domains"] = sorted(set(t["domains"]) | {domain})
            t["eligible_roles"] = sorted(set(t["eligible_roles"]) | {"examiner"})
    return teachers


def _make_students(
    rng: Random,
    count: int,
    domains: list[str],
    teachers: list[dict[str, Any]],
    eligible_rate: float,
) -> list[dict[str, Any]]:
    """Tire domaine, encadrant (couvrant le domaine, le moins chargé) et admissibilité."""
    supervised: Counter[str] = Counter()
    students = []
    for index in range(count):
        domain = domains[index % len(domains)] if index < len(domains) else rng.choice(domains)
        covering = [t["id"] for t in teachers if domain in t["domains"]] or [
            t["id"] for t in teachers
        ]
        supervisor = min(covering, key=lambda tid: (supervised[tid], rng.random()))
        supervised[supervisor] += 1
        students.append(
            {
                "id": f"student_{index + 1:03d}",
                "domain": domain,
                "supervisor_id": supervisor,
                "eligible_final": rng.random() < eligible_rate,
            }
        )
    # Mélange garanti d'admissibles et de non-admissibles.
    if count >= 3:
        students[0]["eligible_final"] = True
        students[-1]["eligible_final"] = False
    return students


# ----------------------------------------------------------------------
# Planning témoin
# ----------------------------------------------------------------------
@dataclass
class _Calendar:
    """Occupation courante pendant la construction du témoin."""

    busy: set[tuple[str, int, int]] = field(default_factory=set)
    teacher_day: Counter[tuple[str, int]] = field(default_factory=Counter)
    room_day: Counter[tuple[str, int]] = field(default_factory=Counter)
    load: Counter[str] = field(default_factory=Counter)

    def teachers_free(self, teachers: tuple[str, ...], day: int, slot: int) -> bool:
        return all(
            (t, day, slot) not in self.busy and self.teacher_day[(t, day)] < _NOMINAL_TEACHER_CAP
            for t in teachers
        )

    def book(
        self,
        people: tuple[str, ...],
        teachers: tuple[str, ...],
        day: int,
        slot: int,
        room: str | None,
    ) -> None:
        for p in people:
            self.busy.add((p, day, slot))
        for t in teachers:
            self.teacher_day[(t, day)] += 1
            self.load[t] += 1
        if room is not None:
            self.busy.add((room, day, slot))
            self.room_day[(room, day)] += 1


def _plan_witness(
    rng: Random,
    teachers: list[dict[str, Any]],
    students: list[dict[str, Any]],
    rooms: list[str],
    pre_days: list[int],
    final_days: list[int],
    slots: int,
) -> tuple[list[dict[str, Any]] | None, str]:
    """Construit un planning témoin ; retourne ``(séances, "")`` ou ``(None, phase en échec)``."""
    presidents = [t["id"] for t in teachers if "president" in t["eligible_roles"]]
    examiners = {
        d: [t["id"] for t in teachers if "examiner" in t["eligible_roles"] and d in t["domains"]]
        for d in {s["domain"] for s in students}
    }
    cal = _Calendar()
    sessions: list[dict[str, Any]] = []
    time_slots = {
        "predefence": [(d, k) for d in pre_days for k in range(slots)],
        "final": [(d, k) for d in final_days for k in range(slots)],
    }
    order = students[:]
    rng.shuffle(order)
    order.sort(key=lambda s: not s["eligible_final"])  # les finales d'abord
    for student in order:
        sid, sup, eligible = student["id"], student["supervisor_id"], student["eligible_final"]
        pairs = [
            (p, e)
            for p in presidents
            for e in examiners[student["domain"]]
            if p != e and not (eligible and sup in (p, e))
        ]
        if not pairs:
            return None, "jury"
        pairs.sort(key=lambda pe: (cal.load[pe[0]] + cal.load[pe[1]], rng.random()))
        placed = False
        failed_phase = "predefence"
        for p, e in pairs[:_PAIRS_TRIED]:
            pre = _find_slot(rng, cal, time_slots["predefence"], sid, (p, e), [None])
            if pre is None:
                continue
            final = None
            if eligible:
                final = _find_slot(rng, cal, time_slots["final"], sid, (p, e, sup), rooms)
                if final is None:
                    failed_phase = "final"
                    continue
            cal.book((sid, p, e), (p, e), pre[0], pre[1], None)
            sessions.append(_session(sid, "predefence", pre[0], pre[1], None, p, e))
            if final is not None:
                cal.book((sid, p, e, sup), (p, e, sup), *final)
                sessions.append(_session(sid, "final", final[0], final[1], final[2], p, e))
            placed = True
            break
        if not placed:
            return None, failed_phase
    return sessions, ""


def _find_slot(
    rng: Random,
    cal: _Calendar,
    candidates: list[tuple[int, int]],
    student: str,
    teachers: tuple[str, ...],
    rooms: list[str | None],
) -> tuple[int, int, Any] | None:
    """Premier créneau libre (ordre aléatoire) pour l'étudiant, les enseignants et une salle."""
    order = candidates[:]
    rng.shuffle(order)
    for day, slot in order:
        if (student, day, slot) in cal.busy or not cal.teachers_free(teachers, day, slot):
            continue
        for room in rooms:
            if room is None or ((room, day, slot) not in cal.busy):
                return day, slot, room
    return None


def _session(
    student: str, phase: str, day: int, slot: int, room: str | None, president: str, examiner: str
) -> dict[str, Any]:
    return {
        "student_id": student,
        "phase": phase,
        "day": day,
        "slot": slot,
        "room_id": room,
        "president_id": president,
        "examiner_id": examiner,
    }


# ----------------------------------------------------------------------
# Disponibilités et plafonds
# ----------------------------------------------------------------------
def _availability(
    rng: Random, forced: set[tuple[int, int]], days: int, slots: int, density: float
) -> list[dict[str, Any]]:
    """Créneaux forcés (témoin) plus un tirage de Bernoulli de paramètre ``density``.

    Les disponibilités sont tirées par demi-journée puis par créneau, ce qui
    produit des plages réalistes plutôt qu'un bruit uniforme.
    """
    entries = []
    half = max(1, slots // 2)
    for day in range(days):
        chosen = {k for (d, k) in forced if d == day}
        for start in range(0, slots, half):
            if rng.random() < min(1.0, density * 1.15):
                chosen.update(
                    k for k in range(start, min(slots, start + half)) if rng.random() < 0.9
                )
        if chosen:
            entries.append({"day": day, "slots": sorted(chosen)})
    return entries


def _attending(session: dict[str, Any], supervisor: dict[str, str]) -> tuple[str, ...]:
    ids = [session["president_id"], session["examiner_id"]]
    if session["phase"] == "final":
        ids.append(supervisor[session["student_id"]])
    return tuple(ids)


# ----------------------------------------------------------------------
# Statistiques
# ----------------------------------------------------------------------
def _density(entities: list[dict[str, Any]], days: int, slots: int) -> float:
    total = days * slots
    values = [sum(len(a["slots"]) for a in e["availability"]) / total for e in entities]
    return round(sum(values) / len(values), 4) if values else 0.0


def _estimate_difficulty(instance: dict[str, Any], variant: str) -> dict[str, Any]:
    """Indicateurs de tension et étiquette de difficulté estimée.

    * ``teacher_load_ratio`` : séances-enseignant requises / capacité utile
      (somme, sur les jours de phase, de ``min(plafond, créneaux disponibles)``).
    * ``room_load_ratio`` : finales / capacité utile des salles.
    Plus un ratio approche 1, plus l'instance est tendue.
    """
    slots = instance["slots_per_day"]
    phase_days = set(instance["predefence_days"]) | set(instance["final_defence_days"])
    final_days = set(instance["final_defence_days"])
    n_final = sum(s["eligible_final"] for s in instance["students"])
    required = 2 * len(instance["students"]) + 3 * n_final
    teacher_capacity = sum(
        min(t["max_sessions_per_day"], len(a["slots"]))
        for t in instance["teachers"]
        for a in t["availability"]
        if a["day"] in phase_days
    )
    room_capacity = sum(
        min(r["max_sessions_per_day"], len(a["slots"]))
        for r in instance["rooms"]
        for a in r["availability"]
        if a["day"] in final_days
    )
    t_ratio = required / teacher_capacity if teacher_capacity else math.inf
    r_ratio = n_final / room_capacity if room_capacity else math.inf
    density = _density(instance["teachers"], instance["days"], slots)
    score = max(t_ratio, r_ratio) + (1 - density)
    label = (
        "facile"
        if score < 0.9
        else "moyenne"
        if score < 1.2
        else "difficile"
        if score < 1.5
        else "très difficile"
    )
    return {
        "teacher_load_ratio": round(t_ratio, 4),
        "room_load_ratio": round(r_ratio, 4),
        "difficulty_score": round(score, 4),
        "estimated_difficulty": label,
        "variant": variant,
    }


# ----------------------------------------------------------------------
# Point d'entrée
# ----------------------------------------------------------------------
def generate_instance(size: str, variant: str, seed: int, *, index: int = 1) -> GeneratedInstance:
    """Génère une instance v4.0 solvable, son témoin et ses statistiques.

    Args:
        size: Clé de :data:`generation.profiles.SIZES`.
        variant: Clé de :data:`generation.profiles.VARIANTS`.
        seed: Graine du tirage (reproductibilité totale).
        index: Numéro de l'instance dans sa série (identifiant).

    Raises:
        KeyError: Taille ou variante inconnue.
        RuntimeError: Aucun témoin trouvé après agrandissement de l'horizon.
    """
    size_p: SizeProfile = SIZES[size]
    var_p: VariantProfile = VARIANTS[variant]
    rng = Random(seed)
    n_students = rng.randint(size_p.min_students, size_p.max_students)
    domains = list(DOMAIN_NAMES[: size_p.domains])
    n_teachers = max(6, round(n_students * var_p.teacher_ratio) + 4)
    n_rooms = max(1, round(size_p.rooms * var_p.room_factor))
    slots = size_p.slots_per_day

    teachers = _make_teachers(rng, n_teachers, domains)
    students = _make_students(rng, n_students, domains, teachers, var_p.eligible_rate)
    rooms = [f"room_{i + 1:03d}" for i in range(n_rooms)]
    n_final = sum(s["eligible_final"] for s in students)

    # Horizon initial estimé à partir de la charge, puis agrandi si besoin.
    jury_teachers = sum(bool(t["eligible_roles"]) for t in teachers)
    per_day = max(1.0, 0.5 * jury_teachers * _NOMINAL_TEACHER_CAP)
    n_pre = max(1, math.ceil(2 * n_students / per_day))
    n_fin = max(
        1, math.ceil(3 * n_final / per_day), math.ceil(n_final / max(1.0, 0.6 * n_rooms * slots))
    )
    gap = rng.choice((0, 1, 1, 2)) if size != "demo" else 1
    for _ in range(_MAX_ATTEMPTS):
        pre_days = list(range(n_pre))
        final_days = list(range(n_pre + gap, n_pre + gap + n_fin))
        sessions, failed = _plan_witness(
            rng, teachers, students, rooms, pre_days, final_days, slots
        )
        if sessions is not None:
            break
        if failed == "jury":
            raise RuntimeError("Aucun binôme admissible pour un étudiant (profil incohérent)")
        if failed == "final":
            n_fin += 1
        else:
            n_pre += 1
    else:
        raise RuntimeError(f"Témoin introuvable pour {size}/{variant}/seed={seed}")

    days = n_pre + gap + n_fin
    supervisor = {s["id"]: s["supervisor_id"] for s in students}

    # Créneaux forcés et charges journalières du témoin.
    forced: defaultdict[str, set[tuple[int, int]]] = defaultdict(set)
    teacher_day: Counter[tuple[str, int]] = Counter()
    room_day: Counter[tuple[str, int]] = Counter()
    for s in sessions:
        forced[s["student_id"]].add((s["day"], s["slot"]))
        for t in _attending(s, supervisor):
            forced[t].add((s["day"], s["slot"]))
            teacher_day[(t, s["day"])] += 1
        if s["room_id"] is not None:
            forced[s["room_id"]].add((s["day"], s["slot"]))
            room_day[(s["room_id"], s["day"])] += 1

    for t in teachers:
        rare = rng.random() < var_p.rare_teacher_rate
        density = var_p.teacher_density / 3 if rare else var_p.teacher_density
        density = min(1.0, max(0.02, density + rng.uniform(-0.1, 0.1)))
        t["availability"] = _availability(rng, forced[t["id"]], days, slots, density)
        peak = max([teacher_day[(t["id"], d)] for d in range(days)] or [0])
        t["max_sessions_per_day"] = max(1, peak + var_p.cap_slack)
    for s in students:
        s["availability"] = _availability(rng, forced[s["id"]], days, slots, var_p.student_density)
    room_items = []
    for i, room in enumerate(rooms):
        if i == 0:
            density = 0.95  # salle très disponible
        elif i == len(rooms) - 1:
            density = min(var_p.room_density, 0.3)  # salle fortement contrainte
        else:
            density = var_p.room_density
        peak = max([room_day[(room, d)] for d in range(days)] or [0])
        room_items.append(
            {
                "id": room,
                "max_sessions_per_day": max(1, peak + var_p.cap_slack + (1 if i == 0 else 0)),
                "availability": _availability(rng, forced[room], days, slots, density),
            }
        )
    # Une salle sans disponibilité est permise par le contrat mais inutile : on
    # garantit au moins un créneau pendant la période des finales.
    for item in room_items:
        if not item["availability"]:
            item["availability"] = [{"day": final_days[0], "slots": [0]}]

    instance_id = f"{size}_{variant}_{index:02d}"
    instance = {
        "schema_version": "4.0",
        "instance_id": instance_id,
        "size": size_p.schema_size,
        "seed": seed,
        "days": days,
        "slots_per_day": slots,
        "predefence_days": pre_days,
        "final_defence_days": final_days,
        "domains": domains,
        "teachers": [
            {
                "id": t["id"],
                "domains": t["domains"],
                "eligible_roles": t["eligible_roles"],
                "max_sessions_per_day": t["max_sessions_per_day"],
                "availability": t["availability"],
            }
            for t in teachers
        ],
        "rooms": room_items,
        "students": [
            {
                "id": s["id"],
                "domain": s["domain"],
                "supervisor_id": s["supervisor_id"],
                "eligible_final": s["eligible_final"],
                "availability": s["availability"],
            }
            for s in students
        ],
    }
    witness = {
        "schema_version": "4.0",
        "instance_id": instance_id,
        "sessions": sorted(
            sessions, key=lambda s: (s["day"], s["slot"], s["student_id"], s["phase"])
        ),
    }
    stats = {
        "instance_id": instance_id,
        "size": size,
        "variant": variant,
        "seed": seed,
        "students": n_students,
        "eligible_final": n_final,
        "sessions": n_students + n_final,
        "teachers": n_teachers,
        "presidents": sum("president" in t["eligible_roles"] for t in teachers),
        "examiners": sum("examiner" in t["eligible_roles"] for t in teachers),
        "rooms": n_rooms,
        "domains": len(domains),
        "days": days,
        "slots_per_day": slots,
        "predefence_days": pre_days,
        "final_defence_days": final_days,
        "teacher_availability_density": _density(instance["teachers"], days, slots),
        "student_availability_density": _density(instance["students"], days, slots),
        "room_availability_density": _density(instance["rooms"], days, slots),
    }
    stats.update(_estimate_difficulty(instance, variant))
    return GeneratedInstance(instance, witness, stats)
