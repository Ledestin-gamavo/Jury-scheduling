"""Traduction des contraintes dures dans le modèle CP-SAT."""

from __future__ import annotations

from collections import defaultdict
from typing import DefaultDict

from core.enums import Phase
from core.instance import Instance
from ortools.sat.python import cp_model

from .budget import check_deadline
from .variables import CPSATVariables


def add_hard_constraints(
    model: cp_model.CpModel,
    instance: Instance,
    variables: CPSATVariables,
    deadline: float | None = None,
) -> None:
    """Ajoute les contraintes d'affectation, de ressources et de continuité.

    Les règles métier sont traduites depuis le contrat v4.0. La validation
    officielle reste exclusivement confiée à ``SolutionValidator``.
    """
    candidates = variables.candidates
    assignments = variables.assignments

    # H1-H2 : exactement une affectation pour chaque phase requise.
    for key in instance.required_sessions():
        model.Add(cp_model.LinearExpr.Sum(variables.by_student_phase[key]) == 1)

    # H21 : le binôme président/examinateur est identique entre les phases.
    # Index en une passe (student, président, examinateur) -> variables par phase.
    eligible = {s.id for s in instance.students if s.eligible_final}
    by_pair: DefaultDict[tuple[str, str, str], dict[Phase, list[cp_model.IntVar]]] = defaultdict(
        lambda: {Phase.PREDEFENCE: [], Phase.FINAL: []}
    )
    for c in candidates:
        if c.student_id in eligible:
            by_pair[(c.student_id, c.president_id, c.examiner_id)][c.phase].append(
                assignments[c.key]
            )
    for phases in by_pair.values():
        model.Add(
            cp_model.LinearExpr.Sum(phases[Phase.PREDEFENCE])
            == cp_model.LinearExpr.Sum(phases[Phase.FINAL])
        )

    check_deadline(deadline)
    # H13-H15 : ressources non chevauchantes.
    teacher_slot: DefaultDict[tuple[str, int, int], list[cp_model.IntVar]] = defaultdict(list)
    student_slot: DefaultDict[tuple[str, int, int], list[cp_model.IntVar]] = defaultdict(list)
    room_slot: DefaultDict[tuple[str, int, int], list[cp_model.IntVar]] = defaultdict(list)
    teacher_day: DefaultDict[tuple[str, int], list[cp_model.IntVar]] = defaultdict(list)
    room_day: DefaultDict[tuple[str, int], list[cp_model.IntVar]] = defaultdict(list)

    for candidate in candidates:
        variable = assignments[candidate.key]
        student_slot[(candidate.student_id, candidate.day, candidate.slot)].append(variable)
        attending = (candidate.president_id, candidate.examiner_id)
        if candidate.phase is Phase.FINAL:
            attending += (candidate.supervisor_id,)
        for teacher_id in attending:
            teacher_slot[(teacher_id, candidate.day, candidate.slot)].append(variable)
            teacher_day[(teacher_id, candidate.day)].append(variable)
        if candidate.room_id is not None:
            room_slot[(candidate.room_id, candidate.day, candidate.slot)].append(variable)
            room_day[(candidate.room_id, candidate.day)].append(variable)

    check_deadline(deadline)
    for values in teacher_slot.values():
        model.Add(cp_model.LinearExpr.Sum(values) <= 1)
    for values in student_slot.values():
        model.Add(cp_model.LinearExpr.Sum(values) <= 1)
    for values in room_slot.values():
        model.Add(cp_model.LinearExpr.Sum(values) <= 1)

    # H19-H20 : plafonds journaliers, toutes phases pour les enseignants.
    for teacher in instance.teachers:
        for day in instance.all_days:
            model.Add(cp_model.LinearExpr.Sum(teacher_day[(teacher.id, day)]) <= teacher.max_sessions_per_day)
    for room in instance.rooms:
        for day in instance.all_days:
            model.Add(cp_model.LinearExpr.Sum(room_day[(room.id, day)]) <= room.max_sessions_per_day)
