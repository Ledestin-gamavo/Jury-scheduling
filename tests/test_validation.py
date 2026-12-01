"""Tests des contraintes dures et de la couverture."""
from core.enums import Phase
from validation import SolutionValidator


def test_reference_solution_is_valid(demo_instance, demo_solution):
    result = SolutionValidator().validate(demo_instance, demo_solution)
    assert result.valid, result.errors


def test_missing_required_session_is_invalid(demo_instance, demo_solution):
    incomplete = demo_solution.copy()
    first = incomplete.sessions[0]
    incomplete.remove(first.student_id, first.phase)
    result = SolutionValidator().validate(demo_instance, incomplete)
    assert not result.valid
    assert any("COVERAGE" in error for error in result.errors)


def test_session_outside_phase_period_is_invalid(demo_instance, demo_solution):
    changed = demo_solution.copy()
    session = changed.sessions[0]
    changed.sessions[0] = session.moved_to(day=demo_instance.days - 1, slot=session.slot)
    result = SolutionValidator().validate(demo_instance, changed)
    assert not result.valid



def test_teacher_overlap_is_rejected(demo_instance, demo_solution):
    changed = demo_solution.copy()
    first = changed.sessions[0]
    second_index = next(
        index for index, item in enumerate(changed.sessions)
        if item.student_id != first.student_id and item.phase is first.phase
    )
    second = changed.sessions[second_index]
    changed.sessions[second_index] = second.moved_to(first.day, first.slot)
    result = SolutionValidator().validate(demo_instance, changed)
    assert not result.valid
    assert any("OVERLAP" in error for error in result.errors)


def test_jury_continuity_is_rejected(demo_instance, demo_solution):
    changed = demo_solution.copy()
    final_index = next(index for index, item in enumerate(changed.sessions)
                       if item.phase is Phase.FINAL)
    final = changed.sessions[final_index]
    changed.sessions[final_index] = final.with_jury("ENS-D", final.examiner_id)
    result = SolutionValidator().validate(demo_instance, changed)
    assert not result.valid
    assert any("CONTINUITY" in error for error in result.errors)
