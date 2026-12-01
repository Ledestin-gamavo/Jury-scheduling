"""Fonctions objectifs correspondant aux métriques du contrat.

Optimisations par rapport à la première version :

* l'occupation d'un enseignant à un créneau, et celle d'une salle par un
  encadrant en finale, sont des **sommes linéaires** et non des booléens
  auxiliaires : les contraintes de non-chevauchement garantissent déjà
  qu'elles valent 0 ou 1 ;
* aucune variable n'est créée pour un couple (enseignant, jour) sans séance
  possible : sa présence et ses créneaux creux valent 0 ;
* les variables de regroupement ne sont créées que pour les enseignants qui
  encadrent au moins un étudiant.

L'occupation en ligne d'un encadrant reste un OU logique : plusieurs de ses
étudiants peuvent passer en même temps et ne comptent alors que pour un
créneau.
"""

from __future__ import annotations

from typing import Any

from ortools.sat.python import cp_model

from core.enums import Phase
from core.instance import Instance

from metrics.evaluate import DEFAULT_WEIGHTS, METRIC_NAMES
from .budget import check_deadline
from .variables import CPSATVariables


def _or_equivalence(
    model: cp_model.CpModel,
    target: cp_model.IntVar,
    literals: list[cp_model.IntVar],
) -> None:
    """Impose target = OR(literals), y compris lorsque la liste est vide."""
    if not literals:
        model.Add(target == 0)
        return
    for literal in literals:
        model.Add(target >= literal)
    model.Add(target <= cp_model.LinearExpr.Sum(literals))


def _linear_sum(variables: list[cp_model.IntVar]) -> Any:
	"""Somme linéaire des variables, ou la constante 0 si la liste est vide."""
	return sum(variables) if variables else 0


def add_objective(
    model: cp_model.CpModel,
    instance: Instance,
    variables: CPSATVariables,
    weights: Mapping[str, int] | None = None,
    deadline: float | None = None,
) -> dict[str, cp_model.IntVar]:
    """Ajoute la scalarisation pondérée des cinq métriques du projet."""

	``start[k] = occupied[k] ET NON occupied[k-1]``. Les créneaux sans séance
	possible (constante 0) ne créent aucune variable.
	"""
	starts: list[Any] = []
	for slot, active in enumerate(occupied):
		if isinstance(active, int) and active == 0:
			continue
		start = model.NewBoolVar(f"{prefix}_{slot}")
		model.Add(start <= active)
		if slot == 0:
			model.Add(start == active)
		else:
			previous = occupied[slot - 1]
			model.Add(start + previous <= 1)
			model.Add(start >= active - previous)
		starts.append(start)
	return starts


    # f1 : somme des jours de présence de chaque enseignant.
    presence_terms: list[cp_model.IntVar] = []
    # f2 : last_slot - first_slot + 1 - nombre de séances, par enseignant/jour.
    idle_terms: list[cp_model.IntVar] = []
    load_counts: list[cp_model.IntVar] = []
    for teacher in instance.teachers:
        check_deadline(deadline)
        total_count = model.NewIntVar(0, instance.num_required_sessions, f"load_{teacher.id}")
        all_teacher_vars = [v for day in instance.all_days for v in teacher_day[(teacher.id, day)]]
        model.Add(total_count == cp_model.LinearExpr.Sum(all_teacher_vars))
        load_counts.append(total_count)
        for day in instance.all_days:
            occupied: list[cp_model.IntVar] = []
            for slot in instance.all_slots:
                occ = model.NewBoolVar(f"teacher_{teacher.id}_{day}_{slot}_present")
                values = teacher_slot[(teacher.id, day, slot)]
                model.Add(cp_model.LinearExpr.Sum(values) == occ)
                occupied.append(occ)
            active = model.NewBoolVar(f"teacher_{teacher.id}_{day}_active")
            model.Add(sum(occupied) >= active)
            model.Add(sum(occupied) <= instance.slots_per_day * active)
            presence_terms.append(active)
            first_flags: list[cp_model.IntVar] = []
            last_flags: list[cp_model.IntVar] = []
            for slot, occ in enumerate(occupied):
                first = model.NewBoolVar(f"first_{teacher.id}_{day}_{slot}")
                last = model.NewBoolVar(f"last_{teacher.id}_{day}_{slot}")
                _and_not_previous(model, first, occ, occupied[:slot])
                _and_not_previous(model, last, occ, occupied[slot + 1:])
                first_flags.append(first)
                last_flags.append(last)
            first_slot = model.NewIntVar(0, instance.slots_per_day - 1,
                                         f"first_slot_{teacher.id}_{day}")
            last_slot = model.NewIntVar(0, instance.slots_per_day - 1,
                                        f"last_slot_{teacher.id}_{day}")
            model.Add(first_slot == sum(i * flag for i, flag in enumerate(first_flags)))
            model.Add(last_slot == sum(i * flag for i, flag in enumerate(last_flags)))
            span = model.NewIntVar(0, instance.slots_per_day, f"span_{teacher.id}_{day}")
            model.Add(span == last_slot - first_slot + active)
            idle = model.NewIntVar(0, instance.slots_per_day, f"idle_{teacher.id}_{day}")
            model.Add(idle == span - sum(occupied))
            idle_terms.append(idle)

	for candidate in candidates:
		student = instance.student(candidate.student_id)
		attendees = [candidate.president_id, candidate.examiner_id]
		if candidate.phase is Phase.FINAL:
			attendees.append(student.supervisor_id)
			final_slots.setdefault(
				(student.supervisor_id, candidate.day, candidate.room_id or "", candidate.slot),
				[],
			).append(candidate.variable)
			final_by_supervisor.setdefault(student.supervisor_id, []).append(
				candidate.variable
			)
		else:
			online_slots.setdefault(
				(student.supervisor_id, candidate.day, candidate.slot), []
			).append(candidate.variable)
			by_jury_pair.setdefault(
				(candidate.president_id, candidate.examiner_id), []
			).append(candidate.variable)

		for teacher_id in dict.fromkeys(attendees):
			by_teacher.setdefault(teacher_id, []).append(candidate.variable)
			by_teacher_slot.setdefault(
				(teacher_id, candidate.day, candidate.slot), []
			).append(candidate.variable)
			teacher_days.add((teacher_id, candidate.day))

    # f4a : groupes de pré-soutenance par superviseur et par jour.
    online_by_supervisor_slot: DefaultDict[tuple[str, int, int], list[cp_model.IntVar]] = defaultdict(list)
    for candidate in candidates:
        if candidate.phase is Phase.PREDEFENCE:
            online_by_supervisor_slot[(candidate.supervisor_id, candidate.day,
                                       candidate.slot)].append(assignments[candidate.key])
    online_break_terms: list[cp_model.IntVar] = []
    supervisors = tuple(dict.fromkeys(s.supervisor_id for s in instance.students))
    for supervisor_id in supervisors:
        check_deadline(deadline)
        group_starts: list[cp_model.IntVar] = []
        for day in instance.days_for_phase(Phase.PREDEFENCE):
            occupied: list[cp_model.IntVar] = []
            for slot in instance.all_slots:
                occ = model.NewBoolVar(f"online_{supervisor_id}_{day}_{slot}")
                _or_equivalence(model, occ, online_by_supervisor_slot[(supervisor_id, day, slot)])
                occupied.append(occ)
            for slot, occ in enumerate(occupied):
                start = model.NewBoolVar(f"online_group_start_{supervisor_id}_{day}_{slot}")
                _and_not_previous(model, start, occ, occupied[max(0, slot - 1):slot])
                group_starts.append(start)
        group_count = model.NewIntVar(0, instance.num_students, f"online_groups_{supervisor_id}")
        model.Add(group_count == sum(group_starts))
        breaks = model.NewIntVar(0, instance.num_students, f"online_breaks_{supervisor_id}")
        model.AddMaxEquality(breaks, [group_count - 1, 0])
        online_break_terms.append(breaks)

    # f4b : groupes de finales par superviseur, jour et salle.
    final_by_supervisor_room_slot: DefaultDict[tuple[str, int, str, int], list[cp_model.IntVar]] = defaultdict(list)
    for candidate in candidates:
        if candidate.phase is Phase.FINAL and candidate.room_id is not None:
            final_by_supervisor_room_slot[(candidate.supervisor_id, candidate.day,
                                           candidate.room_id, candidate.slot)].append(
                                               assignments[candidate.key])
    final_break_terms: list[cp_model.IntVar] = []
    for supervisor_id in supervisors:
        check_deadline(deadline)
        group_starts = []
        for day in instance.days_for_phase(Phase.FINAL):
            for room in instance.rooms:
                occupied_by_supervisor: list[cp_model.IntVar] = []
                for slot in instance.all_slots:
                    occ = model.NewBoolVar(
                        f"final_{supervisor_id}_{day}_{room.id}_{slot}"
                    )
                    _or_equivalence(
                        model, occ,
                        final_by_supervisor_room_slot[(supervisor_id, day, room.id, slot)],
                    )
                    occupied_by_supervisor.append(occ)
                for slot, occ in enumerate(occupied_by_supervisor):
                    start = model.NewBoolVar(
                        f"final_group_start_{supervisor_id}_{day}_{room.id}_{slot}"
                    )
                    previous_same = occupied_by_supervisor[slot - 1:slot]
                    _and_not_previous(model, start, occ, previous_same)
                    group_starts.append(start)
        group_count = model.NewIntVar(0, instance.num_students, f"final_groups_{supervisor_id}")
        model.Add(group_count == sum(group_starts))
        breaks = model.NewIntVar(0, instance.num_students, f"final_breaks_{supervisor_id}")
        model.AddMaxEquality(breaks, [group_count - 1, 0])
        final_break_terms.append(breaks)

	# Métrique 3 : écart de charge, sur TOUS les enseignants (charge 0 incluse).
	loads = [_linear_sum(by_teacher[teacher.id]) for teacher in instance.teachers]
	minimum = model.NewIntVar(0, instance.num_required_sessions, "minimum_teacher_load")
	maximum = model.NewIntVar(0, instance.num_required_sessions, "maximum_teacher_load")
	model.AddMinEquality(minimum, loads)
	model.AddMaxEquality(maximum, loads)
	load_range = maximum - minimum

    # f5 : nombre de couples ordonnés distincts employés en pré-soutenance.
    vars_by_pair: DefaultDict[tuple[str, str], list[cp_model.IntVar]] = defaultdict(list)
    for c in candidates:
        if c.phase is Phase.PREDEFENCE:
            vars_by_pair[(c.president_id, c.examiner_id)].append(assignments[c.key])
    pairs = tuple(sorted(vars_by_pair))
    pair_used: list[cp_model.IntVar] = []
    for index, pair in enumerate(pairs):
        used = model.NewBoolVar(f"jury_pair_used_{index}")
        _or_equivalence(model, used, vars_by_pair[pair])
        pair_used.append(used)
    f5 = model.NewIntVar(0, max(1, len(pairs)), "metric_distinct_jury_pairs")
    model.Add(f5 == sum(pair_used))

	# Métrique 4 : ruptures de groupes, pour les seuls encadrants effectifs.
	group_break_terms: list[Any] = []
	supervisor_ids = list(dict.fromkeys(student.supervisor_id for student in instance.students))
	for supervisor_id in supervisor_ids:
		all_online_slots: list[cp_model.IntVar] = []
		for day in instance.days_for_phase(Phase.PREDEFENCE):
			occupied: list[Any] = []
			for slot in instance.all_slots:
				variables = online_slots.get((supervisor_id, day, slot), [])
				if variables:
					# OU logique : des séances simultanées comptent pour un créneau.
					occupied.append(
						_or_variable(model, variables, f"online_{supervisor_id}_{day}_{slot}")
					)
				else:
					occupied.append(0)
			group_break_terms.extend(
				_group_starts(model, occupied, f"online_start_{supervisor_id}_{day}")
			)
			all_online_slots.extend(expr for expr in occupied if not isinstance(expr, int))
		if all_online_slots:
			group_break_terms.append(
				-_or_variable(model, all_online_slots, f"online_active_{supervisor_id}")
			)

		for day in instance.days_for_phase(Phase.FINAL):
			for room in instance.rooms:
				# Somme <= 1 grâce à la contrainte de non-chevauchement salle.
				occupied = [
					_linear_sum(final_slots.get((supervisor_id, day, room.id, slot), []))
					for slot in instance.all_slots
				]
				group_break_terms.extend(
					_group_starts(model, occupied, f"final_start_{supervisor_id}_{day}_{room.id}")
				)
		if final_by_supervisor.get(supervisor_id):
			group_break_terms.append(
				-_or_variable(
					model,
					final_by_supervisor[supervisor_id],
					f"final_active_{supervisor_id}",
				)
			)

	return (
		sum(presence_terms),
		sum(idle_terms),
		load_range,
		sum(group_break_terms),
		sum(jury_terms),
	)