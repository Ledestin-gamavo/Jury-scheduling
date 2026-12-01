"""Tests des vues sans dépendre du backend graphique."""
from visualization import solution_dashboard_data, teacher_sessions, room_sessions


def test_dashboard_data_uses_official_validator(demo_instance, demo_solution):
    data = solution_dashboard_data(demo_instance, demo_solution)
    assert data["valid"] is True
    assert data["num_sessions"] == len(demo_solution)
    assert set(data["sessions_by_phase"]) == {"predefence", "final"}
    assert set(data["metrics"]) >= {
        "teacher_presence_days", "teacher_idle_slots", "teacher_load_range",
        "supervisor_group_breaks", "distinct_jury_pairs"
    }


def test_teacher_and_room_views_filter_correctly(demo_instance, demo_solution):
    teacher_id = demo_instance.teachers[0].id
    sessions = teacher_sessions(demo_instance, demo_solution, teacher_id)
    assert all(teacher_id in demo_instance.attending_teacher_ids(s) for s in sessions)
    room_id = demo_instance.rooms[0].id
    room_items = room_sessions(demo_instance, demo_solution, room_id)
    assert all(s.room_id == room_id for s in room_items)
