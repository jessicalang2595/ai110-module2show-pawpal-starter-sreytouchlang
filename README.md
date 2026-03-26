# PawPal+ (Module 2 Project)

You are building **PawPal+**, a Streamlit app that helps a pet owner plan care tasks for their pet.

## Scenario

A busy pet owner needs help staying consistent with pet care. They want an assistant that can:

- Track pet care tasks (walks, feeding, meds, enrichment, grooming, etc.)
- Consider constraints (time available, priority, owner preferences)
- Produce a daily plan and explain why it chose that plan

Your job is to design the system first (UML), then implement the logic in Python, then connect it to the Streamlit UI.

## What you will build

Your final app should:

- Let a user enter basic owner + pet info
- Let a user add/edit tasks (duration + priority at minimum)
- Generate a daily schedule/plan based on constraints and priorities
- Display the plan clearly (and ideally explain the reasoning)
- Include tests for the most important scheduling behaviors

## Smarter Scheduling

The scheduler includes four algorithmic features beyond basic task storage:

| Feature | Where | How it works |
| --- | --- | --- |
| **Sorting** | `Scheduler.sort_by_time()` | Tasks are always displayed morning → afternoon → evening → night → any using a ranked index list as a sort key. |
| **Filtering** | `Scheduler.filter_tasks()` | Accepts optional `pet_name` and `completed` arguments; returns only the matching `(pet, task)` pairs. |
| **Recurring tasks** | `Task.mark_complete(pet=...)` | Completing a `daily` task auto-creates the next one due tomorrow; `weekly` tasks recur in 7 days. Pass the owning `Pet` to have it added automatically. |
| **Conflict detection** | `Scheduler.detect_conflicts()` | Groups pending tasks by time slot; any slot with more than one task generates a human-readable warning string (no crash). |

## Testing PawPal+

### Run the tests

```bash
python -m pytest tests/test_pawpal.py -v
```

### What the tests cover

| Category | Tests | What is verified |
| --- | --- | --- |
| **Core behaviour** | 2 | `mark_complete()` flips status; `add_task()` grows the task list |
| **Sorting** | 1 | Tasks added out of order come back in morning → afternoon → evening sequence |
| **Filtering** | 3 | Filter by pet name (case-insensitive), by completion status, and with no filter (returns all) |
| **Recurring tasks** | 4 | Daily → +1 day; weekly → +7 days; "as needed" → no spawn; auto-add to pet on completion |
| **Conflict detection** | 4 | No warnings on clean schedule; warning fired for same-slot tasks; completed tasks ignored; warning text contains pet and task names |
| **Edge cases** | 6 | Pet with no tasks; owner with no pets; unknown slot sorts last; recurrence copies metadata; double-complete behaviour documented; multi-slot warnings each get their own line |

**Total: 20 tests — all passing.**

### Confidence level: ★★★★☆

The happy paths and the most important edge cases are all covered. The one gap is duration-aware conflict detection: the scheduler currently flags any two tasks in the same named slot as a conflict, even if they would fit comfortably in sequence. A future test suite would add clock-time arithmetic and test overlapping windows more precisely.

## Getting started

### Setup

```bash
python3 -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### Run the app

```bash
streamlit run app.py
```

The app will open in your browser at `http://localhost:8501`.

### Suggested workflow

1. Read the scenario carefully and identify requirements and edge cases.
2. Draft a UML diagram (classes, attributes, methods, relationships).
3. Convert UML into Python class stubs (no logic yet).
4. Implement scheduling logic in small increments.
5. Add tests to verify key behaviors.
6. Connect your logic to the Streamlit UI in `app.py`.
7. Refine UML so it matches what you actually built.

## Extensions and Challenges

Finished early or want to challenge yourself? Try extending PawPal+ with new features or smarter functionality. Each idea below builds on what you've already learned while letting you explore new tools or techniques.

### Challenge 1: Advanced Algorithmic Capability via Agent Mode

Add a third algorithmic capability (like "next available slot", weighted prioritization, etc.) that goes beyond the basic requirements.
In your README.md, document how Agent Mode was used to implement the logic.

### Challenge 2: Data Persistence with Agent Mode

Make your PawPal+ system remember pets and tasks between runs by saving them to a `data.json` file.

Use Agent Mode to plan and execute the changes. Tell the Agent: "Add `save_to_json` and `load_from_json` methods to the `Owner` class in `pawpal_system.py`, then update the Streamlit state in `app.py` to load this data on startup".

Persistence can be tricky with complex objects. Ask Copilot how to use a library like `marshmallow` or a custom dictionary conversion to handle JSON serialization.

### Challenge 3: Advanced Priority Scheduling and UI

Go beyond simple time sorting by adding Priority-Based Scheduling.
Add a "Priority" level (Low, Medium, High) to your `Task` class and update your `Scheduler` to sort by priority first, then by time.
Use the Fix with Copilot or Inline Chat features to add emojis or color-coding to your Streamlit table based on task priority (e.g., 🔴 for High, 🟡 for Medium).

### Challenge 4: Professional UI and Output Formatting

Add some user-friendly output such as color-coded status indicators, emojis for different task types, or structured CLI tables using libraries like `tabulate`.
This formatting should significantly improve the readability and the overall "feel" of the assistant.

### Challenge 5: Multi-Model Prompt Comparison

Choose a complex algorithmic task (like the logic for rescheduling weekly tasks) and ask for a solution from two different models (e.g., OpenAI vs. Claude or Gemini).
In your `reflection.md`, add a **Prompt Comparison** section documenting which model provided a more modular or "Pythonic" solution and why.

> 📍 **Checkpoint:** You've gone beyond the base requirements and made PawPal+ more capable and professional! These extensions demonstrate your ability to use AI for high-level system planning, data management, and user experience design.
