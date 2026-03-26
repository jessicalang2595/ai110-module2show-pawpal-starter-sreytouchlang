# PawPal+ Project Reflection

## 1. System Design

**a. Initial design**
My initial UML design included three main classes: Pet, Task, and Scheduler. The Pet class stored pet information like name, type, and age. The Task class held task details such as type, duration, priority, and time preferences. The Scheduler class was responsible for taking a list of pets and tasks and assigning them into a daily schedule.

**b. Design changes**
Yes, my design changed. Originally I planned to have the Scheduler directly contain all scheduling logic in one method, but during implementation I realized it made more sense to break it into smaller helper methods — one for filtering available tasks, one for resolving conflicts, and one for outputting the final schedule. This made the code easier to test and debug.

---

## 2. Scheduling Logic and Tradeoffs

**a. Constraints and priorities**
The scheduler considers time windows (morning, afternoon, evening), task priority (e.g., feeding before grooming), and pet-specific preferences (like a dog needing a walk before meals). I prioritized time and priority first because missing a feeding window has a real consequence, while preference-based tasks are more flexible.

**b. Tradeoffs**
One tradeoff is that the scheduler always places high-priority tasks first, even if that creates a less "balanced" looking schedule. This is reasonable because in a pet care context, health-critical tasks like medication or feeding should never be deprioritized for aesthetic scheduling balance.

A second tradeoff is in conflict detection: the scheduler flags any two pending tasks that share the same named time slot (e.g., both "morning") as a conflict, even if a real-world morning has plenty of room for multiple short tasks. A more precise approach would track actual start/end times and only warn on true overlaps, but that requires every task to carry an explicit duration and start time — adding significant data-entry friction for the user. The current approach is a deliberate simplification: it trades precision for usability, surfacing potential crowding without demanding exact scheduling data up front.

---

## 3. AI Collaboration

**a. How you used AI**
I used AI mostly for brainstorming the initial class structure and for debugging logic errors in my scheduling algorithm. The most helpful prompts were specific ones like "why would this loop skip the last task?" rather than vague ones like "fix my code."

**b. Judgment and verification**
At one point, AI suggested flattening all tasks into a single list and sorting by priority alone. I didn't accept that because it ignored time-window constraints entirely — a task with high priority but an "evening only" window could end up scheduled in the morning. I verified this by tracing through a sample input manually.

**c. AI tool strategy (VS Code Copilot)**

**Which features were most effective?** The most effective feature was **Inline Chat** scoped to a single method. Asking "what edge cases could break this sort?" on just `sort_by_time()` produced focused, actionable suggestions without touching unrelated code. **Agent Mode** was useful for cross-file changes — when recurring task logic required coordinating changes in both `Task.mark_complete()` and `Pet.add_task()`, Agent Mode could see both files and propose a consistent change. Chat with `#codebase` worked well for orientation questions at the start of a phase, like generating a test plan or understanding how classes should interact.

**One suggestion I rejected:** During the conflict detection phase, Copilot suggested using a nested loop to compare every pair of tasks — an O(n²) approach. I replaced it with a `defaultdict` that groups tasks by slot in a single O(n) pass. The AI's version was easier to read for two tasks but would degrade noticeably with 50+ tasks across many pets. I kept the `defaultdict` version and added a comment explaining the choice, so future readers understand it wasn't accidental.

**How separate chat sessions helped:** Using a fresh chat session for each phase (design, implementation, testing, polish) prevented context bleed. When I opened the testing session, Copilot wasn't carrying assumptions from the implementation phase — it evaluated the code as a reviewer would, not as the author. This produced more honest test suggestions, including edge cases the implementation chat had glossed over (empty owner, unknown time slots). It mirrors a real team workflow where the person who writes the code isn't the same person who reviews it.

**Lead architect takeaway:** The most important skill in AI-assisted engineering is knowing when to stop accepting suggestions. AI is fast at generating plausible-looking code, but "plausible" and "correct for this design" are different things. Every suggestion I accepted, I first asked: "Does this fit the data model I chose, or is it pulling the design in a different direction?" Several times the AI assumed a flat list of tasks with no pet structure — which would have worked for one pet but collapsed for multiple. Staying clear on my own design intent before asking for help made the AI a multiplier rather than a detour.

---

## 4. Testing and Verification

**a. What you tested**
I tested basic scheduling with one pet and multiple tasks, scheduling conflicts where two high-priority tasks overlapped in the same time window, and edge cases like an empty task list or a pet with no preferences set.

**b. Confidence**
I'm reasonably confident it works for the cases I tested. If I had more time, I'd test scheduling with 5+ pets simultaneously, tasks that span multiple time windows, and what happens when all time slots are already full.

---

## 5. Reflection

**a. What went well**
I'm most satisfied with how clean the Scheduler class turned out after refactoring. Breaking it into smaller methods made the logic much easier to follow and test.

**b. What you would improve**
I would redesign the priority system to support weighted priorities instead of simple high/medium/low labels. A numeric weight system would give the scheduler more flexibility when resolving conflicts.

**c. Key takeaway**
The biggest thing I learned is that AI is most useful as a thought partner, not a code generator. The best results came when I explained my reasoning and asked AI to challenge it, not when I asked it to write code for me.
