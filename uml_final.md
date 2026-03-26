# PawPal+ — Final Class Diagram

```mermaid
classDiagram
    direction TB

    class Task {
        +String description
        +String time
        +String frequency
        +bool completed
        +date due_date
        +mark_complete(pet) Task|None
        -_spawn_next() Task|None
    }

    class Pet {
        +String name
        +String species
        +int age
        +List~Task~ tasks
        +add_task(task)
        +get_profile() String
    }

    class Owner {
        +String name
        +List~Pet~ pets
        +add_pet(pet)
        +get_all_tasks() List~Tuple~
    }

    class Scheduler {
        +List TIME_ORDER
        +Owner owner
        +get_schedule() List
        +sort_by_time(pairs) List
        +filter_tasks(pet_name, completed) List
        +detect_conflicts() List~String~
        +display_schedule()
    }

    Pet "1" *-- "0..*" Task : contains
    Owner "1" *-- "1..*" Pet : manages
    Scheduler --> Owner : reads via get_all_tasks()
    Task ..> Task : spawns next (recurring)
```

## Relationships explained

| Arrow | Meaning |
| --- | --- |
| `*--` (composition) | `Owner` owns `Pet` objects; `Pet` owns `Task` objects — they don't exist independently |
| `-->` (dependency) | `Scheduler` holds a reference to `Owner` and calls `get_all_tasks()` to retrieve data |
| `..>` (dashed dependency) | `Task._spawn_next()` creates a new `Task` instance — a self-referential spawn |

## Changes from initial design

| Initial assumption | What changed | Why |
| --- | --- | --- |
| `Scheduler` held a list of tasks directly | `Scheduler` now holds an `Owner` and asks it for tasks | Supports multiple pets cleanly; Owner is the single source of truth |
| Single `build_schedule()` method | Split into `get_schedule()`, `sort_by_time()`, `filter_tasks()`, `detect_conflicts()` | Smaller methods are independently testable |
| `Task` had `priority` and `duration_minutes` | Replaced with `time` (slot name) and `frequency` | Simpler data model for the scope of this project |
| No `Owner` class | `Owner` added as explicit top-level aggregate | Needed to manage multiple pets and provide `get_all_tasks()` |
| `Task.mark_complete()` had no return value | Now returns a new `Task` for recurring frequencies | Enables automatic recurrence without Scheduler needing to know task internals |
