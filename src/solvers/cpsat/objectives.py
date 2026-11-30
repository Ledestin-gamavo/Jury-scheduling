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

from .variables import Candidate

__all__ = ["build_objective_terms"]


def _or_variable(
	model: cp_model.CpModel, variables: list[Any], name: str
) -> cp_model.IntVar:
	"""Crée un booléen égal au OU (maximum) des expressions 0/1 données."""
	result = model.NewBoolVar(name)
	if variables:
		model.AddMaxEquality(result, variables)
	else:
		model.Add(result == 0)
	return result


def _linear_sum(variables: list[cp_model.IntVar]) -> Any:
	"""Somme linéaire des variables, ou la constante 0 si la liste est vide."""
	return sum(variables) if variables else 0


def _group_starts(
	model: cp_model.CpModel, occupied: list[Any], prefix: str
) -> list[Any]:
	"""Retourne, pour chaque créneau, un indicateur « début de groupe ».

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


def build_objective_terms(
	model: cp_model.CpModel, instance: Instance, candidates: list[Candidate]
) -> tuple[Any, Any, Any, Any, Any]:
	"""Construit les expressions des cinq métriques, dans l'ordre du contrat."""
	by_teacher_slot: dict[tuple[str, int, int], list[cp_model.IntVar]] = {}
	by_teacher: dict[str, list[cp_model.IntVar]] = {
		teacher.id: [] for teacher in instance.teachers
	}
	by_jury_pair: dict[tuple[str, str], list[cp_model.IntVar]] = {}
	online_slots: dict[tuple[str, int, int], list[cp_model.IntVar]] = {}
	final_slots: dict[tuple[str, int, str, int], list[cp_model.IntVar]] = {}
	final_by_supervisor: dict[str, list[cp_model.IntVar]] = {}
	teacher_days: set[tuple[str, int]] = set()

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

	# Métriques 1 et 2 : présence et créneaux creux, seulement pour les couples
	# (enseignant, jour) où une séance est possible.
	slots_per_day = instance.slots_per_day
	presence_terms: list[cp_model.IntVar] = []
	idle_terms: list[cp_model.IntVar] = []
	for teacher in instance.teachers:
		for day in instance.all_days:
			if (teacher.id, day) not in teacher_days:
				continue
			# Somme <= 1 grâce à la contrainte de non-chevauchement enseignant.
			occupied = [
				_linear_sum(by_teacher_slot.get((teacher.id, day, slot), []))
				for slot in instance.all_slots
			]
			possible = [expr for expr in occupied if not isinstance(expr, int)]
			active = _or_variable(model, possible, f"teacher_{teacher.id}_{day}_active")
			presence_terms.append(active)

			first = model.NewIntVar(0, slots_per_day, f"first_{teacher.id}_{day}")
			last = model.NewIntVar(-slots_per_day, slots_per_day, f"last_{teacher.id}_{day}")
			model.AddMinEquality(
				first,
				[slot + slots_per_day * (1 - occupied[slot]) for slot in instance.all_slots],
			)
			model.AddMaxEquality(
				last,
				[slot - slots_per_day * (1 - occupied[slot]) for slot in instance.all_slots],
			)
			idle = model.NewIntVar(0, max(0, slots_per_day - 1), f"idle_{teacher.id}_{day}")
			model.Add(idle == last - first + 1 - sum(possible)).OnlyEnforceIf(active)
			model.Add(idle == 0).OnlyEnforceIf(active.Not())
			idle_terms.append(idle)

	# Métrique 3 : écart de charge, sur TOUS les enseignants (charge 0 incluse).
	loads = [_linear_sum(by_teacher[teacher.id]) for teacher in instance.teachers]
	minimum = model.NewIntVar(0, instance.num_required_sessions, "minimum_teacher_load")
	maximum = model.NewIntVar(0, instance.num_required_sessions, "maximum_teacher_load")
	model.AddMinEquality(minimum, loads)
	model.AddMaxEquality(maximum, loads)
	load_range = maximum - minimum

	# Métrique 5 : binômes distincts (lus sur les pré-soutenances).
	jury_terms = [
		_or_variable(model, variables, f"jury_pair_{index}")
		for index, variables in enumerate(by_jury_pair.values())
	]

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