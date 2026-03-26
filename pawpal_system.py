from datetime import date, timedelta


class Task:
    """Represents a single pet care activity."""

    def __init__(self, description: str, time: str, frequency: str = "daily",
                 due_date: date = None):
        """Initialize a task with description, scheduled time, frequency, and optional due date."""
        self.description = description
        self.time = time
        self.frequency = frequency
        self.completed = False
        self.due_date = due_date or date.today()

    def mark_complete(self, pet=None) -> "Task | None":
        """Mark this task as completed and return a new Task if it recurs.

        For 'daily' tasks the next occurrence is due tomorrow.
        For 'weekly' tasks the next occurrence is due in 7 days.
        Other frequencies are not auto-renewed.
        If a Pet is passed in, the new task is automatically added to that pet.
        """
        self.completed = True
        next_task = self._spawn_next()
        if next_task and pet is not None:
            pet.add_task(next_task)
        return next_task

    def _spawn_next(self) -> "Task | None":
        """Return a fresh Task for the next occurrence, or None if not recurring."""
        delta = {"daily": 1, "weekly": 7}.get(self.frequency)
        if delta is None:
            return None
        return Task(
            description=self.description,
            time=self.time,
            frequency=self.frequency,
            due_date=self.due_date + timedelta(days=delta),
        )

    def __repr__(self):
        """Return a readable string representation of the task."""
        status = "Done" if self.completed else "Pending"
        return f"[{status}] {self.description} @ {self.time} ({self.frequency})"


class Pet:
    """Stores pet details and a list of care tasks."""

    def __init__(self, name: str, species: str, age: int = 0):
        """Initialize a pet with name, species, age, and an empty task list."""
        self.name = name
        self.species = species
        self.age = age
        self.tasks = []

    def add_task(self, task: Task):
        """Add a care task to this pet's task list."""
        self.tasks.append(task)

    def get_profile(self) -> str:
        """Return a short profile string for this pet."""
        return f"{self.name} ({self.species}, age {self.age})"

    def __repr__(self):
        """Return a readable string representation of the pet."""
        return self.get_profile()


class Owner:
    """Manages multiple pets and provides access to all their tasks."""

    def __init__(self, name: str):
        """Initialize an owner with a name and an empty list of pets."""
        self.name = name
        self.pets = []

    def add_pet(self, pet: Pet):
        """Add a pet to this owner's pet list."""
        self.pets.append(pet)

    def get_all_tasks(self) -> list:
        """Return a flat list of (pet, task) tuples across all pets."""
        all_tasks = []
        for pet in self.pets:
            for task in pet.tasks:
                all_tasks.append((pet, task))
        return all_tasks

    def __repr__(self):
        """Return a readable string representation of the owner."""
        return f"Owner: {self.name} ({len(self.pets)} pet(s))"


class Scheduler:
    """Retrieves, organizes, and displays tasks across all of an owner's pets."""

    TIME_ORDER = ["morning", "afternoon", "evening", "night", "any"]

    def __init__(self, owner: Owner):
        """Initialize the scheduler with a reference to an owner."""
        self.owner = owner

    # ── Sorting ───────────────────────────────────────────────────────────────

    def sort_by_time(self, pairs: list) -> list:
        """Return (pet, task) pairs sorted by the task's time slot.

        Uses TIME_ORDER as the canonical slot ranking so 'morning' always
        comes before 'afternoon', etc.  Slots not in the list fall to the end.
        """
        return sorted(
            pairs,
            key=lambda pair: (
                self.TIME_ORDER.index(pair[1].time)
                if pair[1].time in self.TIME_ORDER
                else len(self.TIME_ORDER)
            ),
        )

    def get_schedule(self) -> list:
        """Return all (pet, task) pairs sorted by scheduled time."""
        return self.sort_by_time(self.owner.get_all_tasks())

    # ── Filtering ─────────────────────────────────────────────────────────────

    def filter_tasks(self, pet_name: str = None, completed: bool = None) -> list:
        """Return (pet, task) pairs filtered by pet name and/or completion status.

        Args:
            pet_name:  Keep only tasks belonging to this pet (case-insensitive).
                       Pass None to include all pets.
            completed: True → only done tasks, False → only pending, None → both.
        """
        results = self.owner.get_all_tasks()
        if pet_name is not None:
            results = [(p, t) for p, t in results
                       if p.name.lower() == pet_name.lower()]
        if completed is not None:
            results = [(p, t) for p, t in results if t.completed == completed]
        return results

    # ── Conflict detection ────────────────────────────────────────────────────

    def detect_conflicts(self) -> list[str]:
        """Return a list of human-readable warning strings for scheduling conflicts.

        A conflict exists when two or more tasks share the exact same time slot.
        The strategy is lightweight: we group by slot and flag any slot that
        contains more than one task, reporting which pets/tasks are involved.
        This deliberately avoids crashing — callers decide what to do with warnings.
        """
        from collections import defaultdict
        slot_map: dict[str, list] = defaultdict(list)

        for pet, task in self.owner.get_all_tasks():
            if not task.completed:
                slot_map[task.time].append((pet, task))

        warnings = []
        for slot, entries in slot_map.items():
            if len(entries) > 1:
                labels = ", ".join(f"{p.name}:'{t.description}'" for p, t in entries)
                warnings.append(
                    f"⚠ Conflict at [{slot.upper()}] — {len(entries)} tasks overlap: {labels}"
                )
        return warnings

    # ── Display ───────────────────────────────────────────────────────────────

    def display_schedule(self):
        """Print a formatted Today's Schedule to the terminal."""
        schedule = self.get_schedule()
        print("=" * 45)
        print(f"  Today's Schedule  —  Owner: {self.owner.name}")
        print("=" * 45)
        if not schedule:
            print("  No tasks scheduled.")
        else:
            current_time = None
            for pet, task in schedule:
                if task.time != current_time:
                    current_time = task.time
                    print(f"\n  [{current_time.upper()}]")
                status = "✓" if task.completed else "○"
                print(f"    {status} {pet.name}: {task.description} ({task.frequency})")
        print("=" * 45)

        conflicts = self.detect_conflicts()
        for warning in conflicts:
            print(warning)
