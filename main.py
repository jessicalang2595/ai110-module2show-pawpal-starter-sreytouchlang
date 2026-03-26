from pawpal_system import Task, Pet, Owner, Scheduler

# ── Setup ─────────────────────────────────────────────────────────────────────
owner = Owner("Alex")

buddy = Pet("Buddy", "Dog", age=3)
luna  = Pet("Luna",  "Cat", age=5)

# Tasks added OUT OF ORDER to show sorting works
buddy.add_task(Task("Evening playtime",  time="evening",   frequency="daily"))
buddy.add_task(Task("Morning walk",      time="morning",   frequency="daily"))
buddy.add_task(Task("Feed breakfast",    time="morning",   frequency="daily"))
buddy.add_task(Task("Vet check-in",      time="afternoon", frequency="weekly"))

luna.add_task(Task("Brush fur",          time="evening",   frequency="every other day"))
luna.add_task(Task("Feed breakfast",     time="morning",   frequency="daily"))
luna.add_task(Task("Administer ear drops", time="afternoon", frequency="weekly"))

owner.add_pet(buddy)
owner.add_pet(luna)

scheduler = Scheduler(owner)

# ── 1. Sorted schedule (tasks were added out of order) ────────────────────────
print("\n── 1. SORTED SCHEDULE ──")
scheduler.display_schedule()

# ── 2. Filtering ──────────────────────────────────────────────────────────────
print("\n── 2. FILTERING ──")

# Mark one task complete first
buddy.tasks[1].mark_complete(pet=buddy)   # "Morning walk" → spawns next occurrence

print("\nBuddy's pending tasks:")
for pet, task in scheduler.filter_tasks(pet_name="Buddy", completed=False):
    print(f"  {task}")

print("\nAll completed tasks:")
for pet, task in scheduler.filter_tasks(completed=True):
    print(f"  {pet.name}: {task}")

# ── 3. Recurring tasks ────────────────────────────────────────────────────────
print("\n── 3. RECURRING TASKS ──")
print(f"Buddy task count before completing 'Feed breakfast': {len(buddy.tasks)}")

feed = next(t for t in buddy.tasks if t.description == "Feed breakfast")
next_task = feed.mark_complete(pet=buddy)   # auto-adds next occurrence to buddy

print(f"Buddy task count after  completing 'Feed breakfast': {len(buddy.tasks)}")
if next_task:
    print(f"New recurring task created: {next_task}")

# ── 4. Conflict detection ─────────────────────────────────────────────────────
print("\n── 4. CONFLICT DETECTION ──")
# Add two more tasks at the same slot to trigger a conflict
luna.add_task(Task("Nail trim",   time="morning", frequency="as needed"))
buddy.add_task(Task("Ear cleaning", time="morning", frequency="weekly"))

conflicts = scheduler.detect_conflicts()
if conflicts:
    for w in conflicts:
        print(w)
else:
    print("No conflicts detected.")
