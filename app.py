import streamlit as st
from pawpal_system import Owner, Pet, Task, Scheduler

# ─────────────────────────────────────────────────────────────────────────────
# Page config
# ─────────────────────────────────────────────────────────────────────────────
st.set_page_config(page_title="PawPal+", page_icon="🐾", layout="centered")

# ─────────────────────────────────────────────────────────────────────────────
# Session-state bootstrap
# Streamlit reruns top-to-bottom on every interaction.
# Storing Owner in session_state ensures pets and tasks survive reruns.
# ─────────────────────────────────────────────────────────────────────────────
if "owner" not in st.session_state:
    st.session_state.owner = Owner("My Household")

owner: Owner = st.session_state.owner

# ─────────────────────────────────────────────────────────────────────────────
# Header
# ─────────────────────────────────────────────────────────────────────────────
st.title("🐾 PawPal+")
st.caption("Smart pet care scheduling — sorted, filtered, and conflict-aware.")
st.divider()

# ─────────────────────────────────────────────────────────────────────────────
# Sidebar — Add Pet
# ─────────────────────────────────────────────────────────────────────────────
with st.sidebar:
    st.header("➕ Add a New Pet")
    with st.form("add_pet_form", clear_on_submit=True):
        pet_name    = st.text_input("Pet name")
        pet_species = st.text_input("Species  (Dog, Cat, …)")
        pet_age     = st.number_input("Age", min_value=0, max_value=30, step=1)
        if st.form_submit_button("Add Pet"):
            if pet_name.strip() and pet_species.strip():
                new_pet = Pet(pet_name.strip(), pet_species.strip(), int(pet_age))
                owner.add_pet(new_pet)
                st.success(f"Added {new_pet.get_profile()}!")
            else:
                st.warning("Fill in both name and species.")

    st.divider()

    # ── Sidebar — Filter controls ─────────────────────────────────────────────
    st.header("🔍 Filter Schedule")
    pet_options   = ["All pets"] + [p.name for p in owner.pets]
    filter_pet    = st.selectbox("Pet", pet_options)
    filter_status = st.radio("Status", ["All", "Pending", "Done"], horizontal=True)

# ─────────────────────────────────────────────────────────────────────────────
# Add a Task
# ─────────────────────────────────────────────────────────────────────────────
st.subheader("Add a Task")

if not owner.pets:
    st.info("Add a pet in the sidebar first.")
else:
    with st.form("add_task_form", clear_on_submit=True):
        col_a, col_b = st.columns(2)
        selected_pet   = col_a.selectbox("Assign to pet", [p.name for p in owner.pets])
        task_desc      = col_b.text_input("Task description")
        col_c, col_d   = st.columns(2)
        task_time      = col_c.selectbox("Time slot", ["morning", "afternoon", "evening", "night", "any"])
        task_frequency = col_d.selectbox("Frequency", ["daily", "weekly", "every other day", "as needed"])
        if st.form_submit_button("➕ Add Task"):
            if task_desc.strip():
                pet_obj  = next(p for p in owner.pets if p.name == selected_pet)
                new_task = Task(task_desc.strip(), time=task_time, frequency=task_frequency)
                pet_obj.add_task(new_task)
                st.success(f"Task **'{task_desc}'** added to {selected_pet}.")
            else:
                st.warning("Please enter a task description.")

st.divider()

# ─────────────────────────────────────────────────────────────────────────────
# Conflict warnings  (shown prominently before the schedule)
# ─────────────────────────────────────────────────────────────────────────────
if owner.pets:
    scheduler  = Scheduler(owner)
    conflicts  = scheduler.detect_conflicts()

    if conflicts:
        with st.expander(
            f"⚠️ {len(conflicts)} scheduling conflict(s) detected — click to review",
            expanded=True,
        ):
            for warning in conflicts:
                st.warning(warning)
            st.caption(
                "Tip: tasks in the same time slot may be hard to complete back-to-back. "
                "Consider moving one to a different slot."
            )

# ─────────────────────────────────────────────────────────────────────────────
# Today's Schedule  (sorted + filtered)
# ─────────────────────────────────────────────────────────────────────────────
st.subheader("📅 Today's Schedule")

all_tasks = owner.get_all_tasks()
if not all_tasks:
    st.info("No tasks yet. Add pets and tasks above.")
else:
    scheduler = Scheduler(owner)

    # Apply sidebar filters via Scheduler.filter_tasks()
    pet_filter    = None if filter_pet    == "All pets" else filter_pet
    status_filter = None if filter_status == "All" else (filter_status == "Done")
    filtered      = scheduler.filter_tasks(pet_name=pet_filter, completed=status_filter)

    # Sort the filtered set by time slot
    schedule = scheduler.sort_by_time(filtered)

    if not schedule:
        st.info("No tasks match the current filter.")
    else:
        # Summary metrics
        total     = len(schedule)
        done_count = sum(1 for _, t in schedule if t.completed)
        col_m1, col_m2, col_m3 = st.columns(3)
        col_m1.metric("Total tasks",   total)
        col_m2.metric("Completed",     done_count)
        col_m3.metric("Pending",       total - done_count)

        st.write("")  # small gap

        current_slot = None
        for pet, task in schedule:
            if task.time != current_slot:
                current_slot = task.time
                st.markdown(f"##### 🕐 {current_slot.capitalize()}")

            col_cb, col_label = st.columns([1, 11])
            cb_key = f"done_{id(task)}"
            if cb_key not in st.session_state:
                st.session_state[cb_key] = task.completed

            checked = col_cb.checkbox("", key=cb_key, label_visibility="collapsed")

            # On first tick: mark complete and auto-spawn recurring next task
            if checked and not task.completed:
                pet_obj   = next(p for p in owner.pets if p.name == pet.name)
                next_task = task.mark_complete(pet=pet_obj)
                if next_task:
                    st.toast(
                        f"Recurring task **'{task.description}'** scheduled for "
                        f"{next_task.due_date.strftime('%b %d')}.",
                        icon="🔁",
                    )

            desc_text = f"~~{task.description}~~" if task.completed else task.description
            col_label.markdown(
                f"{desc_text}  —  **{pet.name}** "
                f"<span style='color:gray;font-size:0.85em'>({task.frequency} · {task.time})</span>",
                unsafe_allow_html=True,
            )

st.divider()

# ─────────────────────────────────────────────────────────────────────────────
# Pet Profiles
# ─────────────────────────────────────────────────────────────────────────────
st.subheader("🐶 Your Pets")

if not owner.pets:
    st.info("No pets added yet.")
else:
    for pet in owner.pets:
        pending_count = sum(1 for t in pet.tasks if not t.completed)
        done_count    = sum(1 for t in pet.tasks if t.completed)
        label = f"{pet.get_profile()}  —  {pending_count} pending / {done_count} done"

        with st.expander(label):
            if not pet.tasks:
                st.write("No tasks yet.")
            else:
                rows = [
                    {
                        "Status":      "✅ Done"    if t.completed else "⬜ Pending",
                        "Task":        t.description,
                        "Time":        t.time,
                        "Frequency":   t.frequency,
                        "Due":         str(t.due_date),
                    }
                    for t in pet.tasks
                ]
                st.table(rows)
