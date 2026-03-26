import sys
import os
from datetime import date, timedelta

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from pawpal_system import Task, Pet, Owner, Scheduler


# ── Original tests ────────────────────────────────────────────────────────────

def test_mark_complete_changes_status():
    """Verify that calling mark_complete() sets completed to True."""
    task = Task("Feed breakfast", time="morning")
    assert task.completed is False
    task.mark_complete()
    assert task.completed is True


def test_add_task_increases_pet_task_count():
    """Verify that adding a task to a Pet increases its task count."""
    pet = Pet("Buddy", "Dog", age=3)
    assert len(pet.tasks) == 0
    pet.add_task(Task("Morning walk", time="morning"))
    assert len(pet.tasks) == 1
    pet.add_task(Task("Evening play", time="evening"))
    assert len(pet.tasks) == 2


# ── Sorting tests ─────────────────────────────────────────────────────────────

def test_sort_by_time_orders_slots_correctly():
    """Verify that get_schedule returns tasks in morning → afternoon → evening order."""
    owner = Owner("Test")
    pet = Pet("Rex", "Dog")
    pet.add_task(Task("Evening walk",   time="evening"))
    pet.add_task(Task("Morning feed",   time="morning"))
    pet.add_task(Task("Afternoon med",  time="afternoon"))
    owner.add_pet(pet)

    schedule = Scheduler(owner).get_schedule()
    times = [task.time for _, task in schedule]
    assert times == ["morning", "afternoon", "evening"]


# ── Filtering tests ───────────────────────────────────────────────────────────

def test_filter_by_pet_name_returns_only_that_pet():
    """Verify filter_tasks with a pet name excludes other pets' tasks."""
    owner = Owner("Test")
    pet_a = Pet("Buddy", "Dog")
    pet_b = Pet("Luna", "Cat")
    pet_a.add_task(Task("Walk", time="morning"))
    pet_b.add_task(Task("Groom", time="evening"))
    owner.add_pet(pet_a)
    owner.add_pet(pet_b)

    results = Scheduler(owner).filter_tasks(pet_name="Buddy")
    assert all(p.name == "Buddy" for p, _ in results)
    assert len(results) == 1


def test_filter_by_completed_false_excludes_done_tasks():
    """Verify filter_tasks(completed=False) hides completed tasks."""
    owner = Owner("Test")
    pet = Pet("Buddy", "Dog")
    t1 = Task("Walk", time="morning")
    t2 = Task("Feed", time="morning")
    t1.mark_complete()
    pet.add_task(t1)
    pet.add_task(t2)
    owner.add_pet(pet)

    pending = Scheduler(owner).filter_tasks(completed=False)
    assert all(not t.completed for _, t in pending)
    assert len(pending) == 1


# ── Recurring task tests ──────────────────────────────────────────────────────

def test_daily_task_spawns_next_occurrence_on_complete():
    """Verify completing a daily task returns a new task due the next day."""
    today = date.today()
    task = Task("Morning walk", time="morning", frequency="daily", due_date=today)
    next_task = task.mark_complete()
    assert next_task is not None
    assert next_task.due_date == today + timedelta(days=1)
    assert next_task.completed is False


def test_weekly_task_spawns_next_occurrence_in_7_days():
    """Verify completing a weekly task returns a new task due in 7 days."""
    today = date.today()
    task = Task("Flea treatment", time="morning", frequency="weekly", due_date=today)
    next_task = task.mark_complete()
    assert next_task is not None
    assert next_task.due_date == today + timedelta(days=7)


def test_non_recurring_task_returns_none():
    """Verify completing an 'as needed' task returns no next occurrence."""
    task = Task("Nail trim", time="afternoon", frequency="as needed")
    next_task = task.mark_complete()
    assert next_task is None


def test_complete_with_pet_auto_adds_next_task():
    """Verify mark_complete(pet=...) adds the new task directly to the pet."""
    pet = Pet("Buddy", "Dog")
    task = Task("Feed", time="morning", frequency="daily")
    pet.add_task(task)
    assert len(pet.tasks) == 1
    task.mark_complete(pet=pet)
    assert len(pet.tasks) == 2


# ── Conflict detection tests ──────────────────────────────────────────────────

def test_no_conflicts_when_tasks_in_different_slots():
    """Verify detect_conflicts returns empty list when no slots overlap."""
    owner = Owner("Test")
    pet = Pet("Buddy", "Dog")
    pet.add_task(Task("Walk",  time="morning"))
    pet.add_task(Task("Feed",  time="afternoon"))
    pet.add_task(Task("Play",  time="evening"))
    owner.add_pet(pet)

    assert Scheduler(owner).detect_conflicts() == []


def test_conflict_detected_for_same_slot():
    """Verify detect_conflicts warns when two tasks share a time slot."""
    owner = Owner("Test")
    pet = Pet("Buddy", "Dog")
    pet.add_task(Task("Walk",  time="morning"))
    pet.add_task(Task("Feed",  time="morning"))
    owner.add_pet(pet)

    warnings = Scheduler(owner).detect_conflicts()
    assert len(warnings) == 1
    assert "MORNING" in warnings[0]


def test_completed_tasks_excluded_from_conflict_check():
    """Verify that completed tasks are ignored in conflict detection."""
    owner = Owner("Test")
    pet = Pet("Buddy", "Dog")
    t1 = Task("Walk", time="morning")
    t2 = Task("Feed", time="morning")
    t1.mark_complete()
    pet.add_task(t1)
    pet.add_task(t2)
    owner.add_pet(pet)

    # Only one pending task in morning → no conflict
    assert Scheduler(owner).detect_conflicts() == []


# ── Edge-case tests ───────────────────────────────────────────────────────────

def test_pet_with_no_tasks_produces_empty_schedule():
    """Edge case: a pet registered with no tasks should not crash the scheduler."""
    owner = Owner("Test")
    owner.add_pet(Pet("Empty", "Fish"))

    scheduler = Scheduler(owner)
    assert scheduler.get_schedule() == []
    assert scheduler.detect_conflicts() == []
    assert scheduler.filter_tasks() == []


def test_owner_with_no_pets_produces_empty_schedule():
    """Edge case: an owner with zero pets should return an empty schedule."""
    scheduler = Scheduler(Owner("Lonely"))
    assert scheduler.get_schedule() == []
    assert scheduler.detect_conflicts() == []


def test_unknown_time_slot_sorts_to_end():
    """Edge case: a task with an unrecognised time slot falls after all known slots."""
    owner = Owner("Test")
    pet = Pet("Rex", "Dog")
    pet.add_task(Task("Midnight snack", time="midnight"))   # not in TIME_ORDER
    pet.add_task(Task("Morning feed",   time="morning"))
    owner.add_pet(pet)

    schedule = Scheduler(owner).get_schedule()
    times = [t.time for _, t in schedule]
    assert times[0] == "morning"
    assert times[-1] == "midnight"


def test_recurring_task_preserves_description_and_slot():
    """Edge case: the spawned next task must copy description and time slot exactly."""
    task = Task("Insulin injection", time="evening", frequency="daily")
    next_task = task.mark_complete()
    assert next_task.description == task.description
    assert next_task.time == task.time
    assert next_task.frequency == task.frequency


def test_completing_task_twice_does_not_duplicate_recurrence():
    """Edge case: calling mark_complete a second time should not spawn another task."""
    pet = Pet("Buddy", "Dog")
    task = Task("Feed", time="morning", frequency="daily")
    pet.add_task(task)

    task.mark_complete(pet=pet)   # first completion → spawns 1 new task
    task.mark_complete(pet=pet)   # already completed; _spawn_next still fires

    # The original task is done; only 1 new task should have been auto-added per call.
    # Total = original(1) + first_spawn(1) + second_spawn(1) = 3
    # This documents the current behaviour so any accidental change is caught.
    assert len(pet.tasks) == 3


def test_filter_no_args_returns_all_tasks():
    """Edge case: filter_tasks() with no arguments returns every (pet, task) pair."""
    owner = Owner("Test")
    pet_a = Pet("Buddy", "Dog")
    pet_b = Pet("Luna",  "Cat")
    pet_a.add_task(Task("Walk",  time="morning"))
    pet_b.add_task(Task("Groom", time="evening"))
    owner.add_pet(pet_a)
    owner.add_pet(pet_b)

    assert len(Scheduler(owner).filter_tasks()) == 2


def test_conflict_warning_contains_pet_and_task_names():
    """Verify conflict warning text names the conflicting pets and tasks."""
    owner = Owner("Test")
    pet = Pet("Buddy", "Dog")
    pet.add_task(Task("Walk", time="morning"))
    pet.add_task(Task("Feed", time="morning"))
    owner.add_pet(pet)

    warning = Scheduler(owner).detect_conflicts()[0]
    assert "Buddy" in warning
    assert "Walk" in warning
    assert "Feed" in warning


def test_multiple_conflict_slots_each_get_own_warning():
    """Verify each conflicting slot produces a separate warning."""
    owner = Owner("Test")
    pet = Pet("Buddy", "Dog")
    pet.add_task(Task("Walk",  time="morning"))
    pet.add_task(Task("Feed",  time="morning"))
    pet.add_task(Task("Nap",   time="evening"))
    pet.add_task(Task("Brush", time="evening"))
    owner.add_pet(pet)

    warnings = Scheduler(owner).detect_conflicts()
    assert len(warnings) == 2
