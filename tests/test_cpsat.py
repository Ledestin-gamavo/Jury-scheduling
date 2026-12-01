import pytest
pytest.importorskip("ortools", reason="OR-Tools requis pour les tests CP-SAT")

from core.enums import Availability, InstanceSize, Phase, Role
from core.instance import Instance
from core.room import Room
from core.student import Student
from core.teacher import Teacher
from solvers.cpsat.cpsat_solver import CPSATStatus, CPSATSolver


def test_cpsat_finds_and_validates_a_complete_schedule() -> None:
	availability = Availability({0: frozenset({0, 1}), 1: frozenset({0, 1})})
	teachers = (
		Teacher.build("supervisor", {"ai"}, (), 2, availability),
		Teacher.build("president", {"ai"}, {Role.PRESIDENT}, 2, availability),
		Teacher.build("examiner", {"ai"}, {Role.EXAMINER}, 2, availability),
	)
	student = Student("student", "ai", "supervisor", True, availability)
	room = Room("room", 2, Availability({1: frozenset({0, 1})}))
	instance = Instance(
		instance_id="tiny",
		size=InstanceSize.DEMO,
		seed=0,
		days=2,
		slots_per_day=2,
		predefence_days=(0,),
		final_defence_days=(1,),
		domains=("ai",),
		teachers=teachers,
		rooms=(room,),
		students=(student,),
	)

	report = CPSATSolver().solve_with_report(instance)

	assert report.status is CPSATStatus.OPTIMAL
	assert report.valid
	assert len(report.solution) == 2
	assert report.solution.get("student", Phase.PREDEFENCE) is not None
	assert report.solution.get("student", Phase.FINAL) is not None
	assert report.evaluation is not None
	assert report.evaluation.as_vector() == (5, 0, 1, 0, 1)


def test_cpsat_counts_supervisor_group_breaks_across_days() -> None:
	teacher_availability = Availability(
		{day: frozenset({0}) for day in range(4)}
	)
	teachers = (
		Teacher.build("supervisor", {"ai"}, (), 1, teacher_availability),
		Teacher.build("president", {"ai"}, {Role.PRESIDENT}, 1, teacher_availability),
		Teacher.build("examiner", {"ai"}, {Role.EXAMINER}, 1, teacher_availability),
	)
	students = (
		Student("student_a", "ai", "supervisor", True, Availability({0: {0}, 2: {0}})),
		Student("student_b", "ai", "supervisor", True, Availability({1: {0}, 3: {0}})),
	)
	room = Room("room", 1, Availability({2: {0}, 3: {0}}))
	instance = Instance(
		instance_id="separated-days",
		size=InstanceSize.DEMO,
		seed=0,
		days=4,
		slots_per_day=1,
		predefence_days=(0, 1),
		final_defence_days=(2, 3),
		domains=("ai",),
		teachers=teachers,
		rooms=(room,),
		students=students,
	)

	report = CPSATSolver().solve_with_report(instance)

	assert report.status is CPSATStatus.OPTIMAL
	assert report.valid
	assert report.evaluation is not None
	assert report.evaluation.as_vector() == (10, 0, 2, 2, 1)


def test_cpsat_budget_includes_model_construction(demo_instance) -> None:
	"""Un budget épuisé pendant la construction ne lance pas la recherche."""
	from solvers.cpsat.cpsat_config import CPSATConfig

	report = CPSATSolver(CPSATConfig(time_limit_seconds=1e-9)).solve_with_report(demo_instance)
	assert report.status is CPSATStatus.UNKNOWN
	assert not report.valid
	assert any("construction" in message for message in report.messages)


def test_cpsat_build_stops_at_the_deadline() -> None:
    """La construction s'interrompt au lieu de dépasser le budget (grandes instances)."""
    import time

    from generation import generate_instance
    from parsers import instance_from_dict
    from solvers.cpsat.cpsat_config import CPSATConfig

    instance = instance_from_dict(generate_instance("medium", "benchmark", seed=2).instance)
    started = time.perf_counter()
    report = CPSATSolver(CPSATConfig(time_limit_seconds=0.05)).solve_with_report(instance)
    assert time.perf_counter() - started < 1.0
    assert report.status is CPSATStatus.UNKNOWN
    assert any("construction" in message for message in report.messages)


def _three_teachers(availability: Availability, cap: int = 2) -> tuple[Teacher, ...]:
	return (
		Teacher.build("supervisor", {"ai"}, (), cap, availability),
		Teacher.build("president", {"ai"}, {Role.PRESIDENT}, cap, availability),
		Teacher.build("examiner", {"ai"}, {Role.EXAMINER}, cap, availability),
	)


def test_cpsat_rejects_structurally_invalid_instance() -> None:
	availability = Availability({0: frozenset({0}), 1: frozenset({0})})
	instance = Instance(
		instance_id="bad-periods",
		size=InstanceSize.DEMO,
		seed=0,
		days=2,
		slots_per_day=1,
		predefence_days=(1,),
		final_defence_days=(0,),
		domains=("ai",),
		teachers=_three_teachers(availability),
		rooms=(Room("room", 1, availability),),
		students=(Student("student", "ai", "supervisor", False, availability),),
	)

	report = CPSATSolver().solve_with_report(instance)

	assert report.status is CPSATStatus.INVALID_INSTANCE
	assert not report.valid
	assert len(report.solution) == 0


def test_cpsat_reports_student_without_admissible_assignment() -> None:
	availability = Availability({0: frozenset({0}), 1: frozenset({0})})
	instance = Instance(
		instance_id="no-candidate",
		size=InstanceSize.DEMO,
		seed=0,
		days=2,
		slots_per_day=1,
		predefence_days=(0,),
		final_defence_days=(1,),
		domains=("ai",),
		teachers=_three_teachers(availability),
		rooms=(Room("room", 1, availability),),
		students=(Student("ghost", "ai", "supervisor", False, Availability.empty()),),
	)

	report = CPSATSolver().solve_with_report(instance)

	assert report.status is CPSATStatus.INFEASIBLE
	assert any("ghost" in message for message in report.messages)


def test_cpsat_respects_room_daily_cap() -> None:
	availability = Availability({0: frozenset({0, 1}), 1: frozenset({0, 1})})
	rooms = (
		Room("room_a", 1, Availability({1: frozenset({0, 1})})),
		Room("room_b", 1, Availability({1: frozenset({0, 1})})),
	)
	students = (
		Student("student_a", "ai", "supervisor", True, availability),
		Student("student_b", "ai", "supervisor", True, availability),
	)
	instance = Instance(
		instance_id="room-cap",
		size=InstanceSize.DEMO,
		seed=0,
		days=2,
		slots_per_day=2,
		predefence_days=(0,),
		final_defence_days=(1,),
		domains=("ai",),
		teachers=_three_teachers(availability),
		rooms=rooms,
		students=students,
	)

	report = CPSATSolver().solve_with_report(instance)

	assert report.status is CPSATStatus.OPTIMAL
	assert report.valid
	finals = [s for s in report.solution if s.phase is Phase.FINAL]
	assert len(finals) == 2
	assert {s.room_id for s in finals} == {"room_a", "room_b"}


def test_cpsat_warm_start_keeps_a_valid_solution() -> None:
	availability = Availability({0: frozenset({0, 1}), 1: frozenset({0, 1})})
	instance = Instance(
		instance_id="warm-start",
		size=InstanceSize.DEMO,
		seed=0,
		days=2,
		slots_per_day=2,
		predefence_days=(0,),
		final_defence_days=(1,),
		domains=("ai",),
		teachers=_three_teachers(availability),
		rooms=(Room("room", 2, Availability({1: frozenset({0, 1})})),),
		students=(Student("student", "ai", "supervisor", True, availability),),
	)
	first = CPSATSolver().solve_with_report(instance)
	assert first.valid

	second = CPSATSolver().solve_with_report(instance, warm_start=first.solution)

	assert second.status is CPSATStatus.OPTIMAL
	assert second.valid
	assert second.evaluation is not None and first.evaluation is not None
	assert second.evaluation.as_vector() == first.evaluation.as_vector()
	assert second.objective_value is not None
	assert second.gap == 0.0
