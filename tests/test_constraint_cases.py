"""Cas limites des contraintes dures (section 4 du sujet).

Chaque cas part d'une instance générée et de son planning témoin (valide),
introduit **une** violation, puis vérifie que :

* le validateur interne la rejette avec le code attendu ;
* le validateur officiel ``references/validator.py`` la rejette aussi.

Numérotation H1 à H21 : voir ``docs/constraints_catalog.md``.
"""

from __future__ import annotations

import copy
from collections import Counter
from typing import Any, Callable

import pytest

from generation import generate_instance
from parsers import instance_from_dict, solution_from_dict
from parsers.schema_checker import ParserError
from validation import SolutionValidator, official_validate

Case = tuple[dict[str, Any], dict[str, Any]]


@pytest.fixture(scope="module")
def base() -> Case:
    generated = generate_instance("small", "balanced", seed=4242)
    assert official_validate(generated.instance, generated.witness)["valid"]
    return generated.instance, generated.witness


def _internal_errors(instance: dict[str, Any], solution: dict[str, Any]) -> list[str]:
    """Erreurs du validateur interne ; une erreur de lecture compte comme un rejet."""
    try:
        inst = instance_from_dict(instance, check_structure=False)
        sol = solution_from_dict(solution, instance=inst)
    except ParserError as exc:
        return [f"[PARSE] {exc}"]
    return list(SolutionValidator().validate(inst, sol).errors)


def _supervisor(instance: dict[str, Any], student_id: str) -> str:
    return next(s["supervisor_id"] for s in instance["students"] if s["id"] == student_id)


def _first(solution: dict[str, Any], phase: str) -> dict[str, Any]:
    return next(s for s in solution["sessions"] if s["phase"] == phase)


def _remove_slot(entity: dict[str, Any], day: int, slot: int) -> None:
    for entry in entity["availability"]:
        if entry["day"] == day:
            entry["slots"] = [k for k in entry["slots"] if k != slot]
    entity["availability"] = [e for e in entity["availability"] if e["slots"]]


def _by_id(items: list[dict[str, Any]], identifier: str) -> dict[str, Any]:
    return next(item for item in items if item["id"] == identifier)


# ----------------------------------------------------------------------
# Mutations : chacune modifie (instance, solution) et retourne le code attendu.
# ----------------------------------------------------------------------
def president_without_role(inst: dict, sol: dict) -> str:  # H8
    teacher = _by_id(inst["teachers"], _first(sol, "predefence")["president_id"])
    teacher["eligible_roles"] = [r for r in teacher["eligible_roles"] if r != "president"]
    return "ROLE_PRESIDENT"


def examiner_without_role(inst: dict, sol: dict) -> str:  # H9
    teacher = _by_id(inst["teachers"], _first(sol, "predefence")["examiner_id"])
    teacher["eligible_roles"] = [r for r in teacher["eligible_roles"] if r != "examiner"]
    return "ROLE_EXAMINER"


def examiner_wrong_domain(inst: dict, sol: dict) -> str:  # H10
    session = _first(sol, "predefence")
    domain = _by_id(inst["students"], session["student_id"])["domain"]
    other = next(d for d in inst["domains"] if d != domain)
    _by_id(inst["teachers"], session["examiner_id"])["domains"] = [other]
    return "ROLE_DOMAIN"


def same_president_and_examiner(inst: dict, sol: dict) -> str:  # H11
    session = _first(sol, "predefence")
    session["examiner_id"] = session["president_id"]
    return "ROLE_DISTINCT"


def supervisor_presides_final(inst: dict, sol: dict) -> str:  # H12
    final = _first(sol, "final")
    supervisor = _supervisor(inst, final["student_id"])
    for s in sol["sessions"]:
        if s["student_id"] == final["student_id"]:
            s["president_id"] = supervisor
    return "ROLE_DISTINCT"


def student_unavailable(inst: dict, sol: dict) -> str:  # H5
    s = _first(sol, "predefence")
    _remove_slot(_by_id(inst["students"], s["student_id"]), s["day"], s["slot"])
    return "AVAIL_STUDENT"


def teacher_unavailable(inst: dict, sol: dict) -> str:  # H6
    s = _first(sol, "predefence")
    _remove_slot(_by_id(inst["teachers"], s["president_id"]), s["day"], s["slot"])
    return "AVAIL_TEACHER"


def supervisor_unavailable_at_final(inst: dict, sol: dict) -> str:  # H7
    s = _first(sol, "final")
    _remove_slot(_by_id(inst["teachers"], _supervisor(inst, s["student_id"])), s["day"], s["slot"])
    return "AVAIL_TEACHER"


def room_unavailable(inst: dict, sol: dict) -> str:  # H18
    s = _first(sol, "final")
    _remove_slot(_by_id(inst["rooms"], s["room_id"]), s["day"], s["slot"])
    return "AVAIL_ROOM"


def predefence_on_final_day(inst: dict, sol: dict) -> str:  # H3
    _first(sol, "predefence")["day"] = inst["final_defence_days"][0]
    return "PERIOD"


def slot_outside_horizon(inst: dict, sol: dict) -> str:  # H4
    _first(sol, "predefence")["slot"] = inst["slots_per_day"]
    return "TIME_BOUNDS"


def room_on_predefence(inst: dict, sol: dict) -> str:  # H16
    _first(sol, "predefence")["room_id"] = inst["rooms"][0]["id"]
    return "ROOM_FORBIDDEN"


def final_without_room(inst: dict, sol: dict) -> str:  # H17
    _first(sol, "final")["room_id"] = None
    return "ROOM_REQUIRED"


def final_for_ineligible_student(inst: dict, sol: dict) -> str:  # H2
    student = next(s for s in inst["students"] if not s["eligible_final"])
    pre = next(s for s in sol["sessions"] if s["student_id"] == student["id"])
    sol["sessions"].append(
        {
            **pre,
            "phase": "final",
            "day": inst["final_defence_days"][0],
            "room_id": inst["rooms"][0]["id"],
        }
    )
    return "COVERAGE"


def duplicated_predefence(inst: dict, sol: dict) -> str:  # H1
    sol["sessions"].append(copy.deepcopy(_first(sol, "predefence")))
    return "COVERAGE"


def continuity_roles_swapped(inst: dict, sol: dict) -> str:  # H21
    final = _first(sol, "final")
    final["president_id"], final["examiner_id"] = final["examiner_id"], final["president_id"]
    return "CONTINUITY"


def teacher_overlap(inst: dict, sol: dict) -> str:  # H13
    a = _first(sol, "predefence")
    b = next(
        s
        for s in sol["sessions"]
        if s["phase"] == "predefence" and s["student_id"] != a["student_id"]
    )
    b["president_id"] = a["president_id"]
    b["day"], b["slot"] = a["day"], a["slot"]
    return "OVERLAP_TEACHER"


def student_overlap(inst: dict, sol: dict) -> str:  # H14
    final = _first(sol, "final")
    pre = next(
        s
        for s in sol["sessions"]
        if s["student_id"] == final["student_id"] and s["phase"] == "predefence"
    )
    final["day"], final["slot"] = pre["day"], pre["slot"]  # viole aussi H3
    return "OVERLAP_STUDENT"


def room_overlap(inst: dict, sol: dict) -> str:  # H15
    finals = [s for s in sol["sessions"] if s["phase"] == "final"]
    finals[1].update(day=finals[0]["day"], slot=finals[0]["slot"], room_id=finals[0]["room_id"])
    return "OVERLAP_ROOM"


def teacher_daily_cap(inst: dict, sol: dict) -> str:  # H19
    counts: Counter[tuple[str, int]] = Counter()
    for s in sol["sessions"]:
        attending = {s["president_id"], s["examiner_id"]}
        if s["phase"] == "final":
            attending.add(_supervisor(inst, s["student_id"]))
        for t in attending:
            counts[(t, s["day"])] += 1
    (teacher, _day), count = counts.most_common(1)[0]
    assert count >= 2, "le témoin doit contenir un enseignant avec 2 séances le même jour"
    _by_id(inst["teachers"], teacher)["max_sessions_per_day"] = count - 1
    return "CAPACITY_TEACHER"


def room_daily_cap(inst: dict, sol: dict) -> str:  # H20
    counts = Counter((s["room_id"], s["day"]) for s in sol["sessions"] if s["phase"] == "final")
    (room, _day), count = counts.most_common(1)[0]
    assert count >= 2, "le témoin doit contenir une salle avec 2 finales le même jour"
    _by_id(inst["rooms"], room)["max_sessions_per_day"] = count - 1
    return "CAPACITY_ROOM"


MUTATIONS: list[Callable[[dict, dict], str]] = [
    duplicated_predefence,
    final_for_ineligible_student,
    predefence_on_final_day,
    slot_outside_horizon,
    student_unavailable,
    teacher_unavailable,
    supervisor_unavailable_at_final,
    president_without_role,
    examiner_without_role,
    examiner_wrong_domain,
    same_president_and_examiner,
    supervisor_presides_final,
    teacher_overlap,
    student_overlap,
    room_overlap,
    room_on_predefence,
    final_without_room,
    room_unavailable,
    teacher_daily_cap,
    room_daily_cap,
    continuity_roles_swapped,
]


def test_witness_is_valid_for_both_validators(base: Case) -> None:
    instance, witness = base
    assert _internal_errors(instance, witness) == []
    assert official_validate(instance, witness)["valid"]


@pytest.mark.parametrize("mutation", MUTATIONS, ids=lambda m: m.__name__)
def test_violation_is_rejected_by_both_validators(base: Case, mutation) -> None:
    instance, solution = copy.deepcopy(base[0]), copy.deepcopy(base[1])
    code = mutation(instance, solution)

    official = official_validate(instance, solution)
    assert not official["valid"], f"{mutation.__name__} accepté par le validateur officiel"

    errors = _internal_errors(instance, solution)
    if mutation in SCHEMA_LEVEL:
        # Le schéma JSON interdit déjà ces fichiers : la lecture échoue.
        assert errors and errors[0].startswith("[PARSE]"), errors[:3]
    else:
        assert any(f"[{code}" in e for e in errors), errors[:5]


SCHEMA_LEVEL = {room_on_predefence, final_without_room}


@pytest.mark.parametrize(
    "phase, code", [("predefence", "ROOM_FORBIDDEN"), ("final", "ROOM_REQUIRED")]
)
def test_room_rules_on_in_memory_sessions(base: Case, phase: str, code: str) -> None:
    """Des objets construits en mémoire (sans lecture JSON) passent par le validateur."""
    inst = instance_from_dict(base[0])
    sol = solution_from_dict(base[1], instance=inst)
    index = next(i for i, s in enumerate(sol.sessions) if s.phase.value == phase)
    room = inst.rooms[0].id if phase == "predefence" else None
    sol.sessions[index] = sol.sessions[index].with_room(room)
    errors = SolutionValidator().validate(inst, sol).errors
    assert any(f"[{code}" in e for e in errors), errors[:5]
