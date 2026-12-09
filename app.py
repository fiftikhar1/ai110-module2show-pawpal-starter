from datetime import date

import streamlit as st

from pawpal_system import Owner, Pet, Scheduler, Task

st.set_page_config(page_title="PawPal+", page_icon="🐾", layout="centered")

if "owner" not in st.session_state:
    st.session_state.owner = Owner(
        name="Jordan",
        available_minutes=90,
        preferences={},
    )

if "scheduler" not in st.session_state:
    st.session_state.scheduler = Scheduler(st.session_state.owner)

if "daily_plan" not in st.session_state:
    st.session_state.daily_plan = None

st.title("🐾 PawPal+")

st.markdown(
    """
Welcome to PawPal+. Add pets and care tasks, then generate a daily plan.
Your owner, pets, tasks, and most recent plan persist for this Streamlit session.
"""
)

with st.expander("Scenario", expanded=True):
    st.markdown(
        """
**PawPal+** is a pet care planning assistant. It helps a pet owner plan care tasks
for their pet(s) based on constraints like time, priority, and preferences.

The demo uses the PawPal+ classes to manage pets and tasks and build a schedule.
"""
    )

with st.expander("What you need to build", expanded=True):
    st.markdown(
        """
At minimum, your system should:
- Represent pet care tasks (what needs to happen, how long it takes, priority)
- Represent the pet and the owner (basic info and preferences)
- Build a plan/schedule for a day that chooses and orders tasks based on constraints
- Explain the plan (why each task was chosen and when it happens)
"""
    )

st.divider()

st.subheader("Owner")
owner_name = st.text_input("Owner name", value=st.session_state.owner.name)
st.session_state.owner.name = owner_name

st.subheader("Add Pet")
with st.form("add_pet_form"):
    new_pet_name = st.text_input("Pet name", value="Mochi")
    new_pet_species = st.selectbox("Species", ["dog", "cat", "other"])
    add_pet_submitted = st.form_submit_button("Add Pet")

if add_pet_submitted:
    if not new_pet_name.strip():
        st.warning("Enter a name for the pet.")
    elif any(
        pet.name.casefold() == new_pet_name.strip().casefold()
        for pet in st.session_state.owner.pets
    ):
        st.warning("A pet with that name already exists.")
    else:
        st.session_state.owner.add_pet(
            Pet(name=new_pet_name.strip(), species=new_pet_species, age=0)
        )
        st.session_state.daily_plan = None

st.subheader("Add Task")
pet_names = [pet.name for pet in st.session_state.owner.pets]
with st.form("add_task_form"):
    task_pet_name = st.selectbox(
        "Pet",
        options=pet_names if pet_names else ["Add a pet first"],
        disabled=not pet_names,
    )
    task_title = st.text_input("Task title", value="Morning walk")
    duration = st.number_input(
        "Duration (minutes)", min_value=1, max_value=240, value=20
    )
    priority = st.selectbox("Priority", ["low", "medium", "high"], index=2)
    frequency_type = st.selectbox("Frequency", ["daily", "weekly"])
    weekdays = [
        "Monday",
        "Tuesday",
        "Wednesday",
        "Thursday",
        "Friday",
        "Saturday",
        "Sunday",
    ]
    weekly_day = st.selectbox(
        "Weekly day",
        weekdays,
        index=weekdays.index(date.today().strftime("%A")),
    )
    add_task_submitted = st.form_submit_button("Add Task")

if add_task_submitted:
    if not pet_names:
        st.warning("Add a pet before adding tasks.")
    elif not task_title.strip():
        st.warning("Enter a title for the task.")
    else:
        pet = next(
            pet
            for pet in st.session_state.owner.pets
            if pet.name == task_pet_name
        )
        pet.add_task(
            Task(
                title=task_title.strip(),
                duration_mins=int(duration),
                priority=priority,
                preferred_time="09:00",
                frequency=(
                    "weekly:" + weekly_day
                    if frequency_type == "weekly"
                    else "daily"
                ),
                completed=False,
            )
        )
        st.session_state.daily_plan = None

incomplete_tasks = [
    (pet, task)
    for pet in st.session_state.owner.pets
    for task in pet.tasks
    if not task.completed
    and (task.due_date is None or task.due_date <= date.today())
    and task.matches_day(date.today().isoformat())
]
if incomplete_tasks:
    st.markdown("### Complete Task")
    for pet, task in incomplete_tasks:
        if st.button(
            "Mark complete: {} - {}".format(pet.name, task.title),
            key="complete_task_{}".format(id(task)),
        ):
            task.mark_complete()
            if task.next_occurrence is not None:
                pet.add_task(task.next_occurrence)
            st.session_state.daily_plan = None

if st.session_state.owner.pets:
    st.markdown("### Pets")
    st.table(
        [
            {"Pet": pet.name, "Species": pet.species, "Tasks": len(pet.tasks)}
            for pet in st.session_state.owner.pets
        ]
    )

task_rows = [
    {
        "Pet": pet.name,
        "Task": task.title,
        "Duration (minutes)": task.duration_mins,
        "Priority": task.priority,
        "Frequency": task.frequency,
        "Completed": task.completed,
        "Due date": task.due_date.isoformat() if task.due_date else "Recurring",
    }
    for pet in st.session_state.owner.pets
    for task in pet.tasks
]

if task_rows:
    st.write("Current tasks:")
    st.table(task_rows)
else:
    st.info("No tasks yet. Add one above.")

st.divider()

st.subheader("Build Schedule")
today_date = date.today()
today = today_date.strftime("%A")
st.caption("Generate a schedule for today ({}) using your saved tasks.".format(today))

if st.button("Generate schedule"):
    st.session_state.daily_plan = st.session_state.scheduler.generate_daily_plan(
        today_date.isoformat()
    )

daily_plan = st.session_state.daily_plan
if daily_plan is not None:
    st.markdown("### Today's Schedule")
    scheduled_entries = daily_plan["scheduled_tasks"]
    pet_names_by_task_id = {
        id(task): pet.name
        for pet in st.session_state.owner.pets
        for task in pet.tasks
    }
    if scheduled_entries:
        for entry in scheduled_entries:
            task = entry["task"]
            st.write(
                "{}-{} | {}: {} ({} min, priority: {})".format(
                    entry["start_time"],
                    entry["end_time"],
                    pet_names_by_task_id.get(id(task), "Unknown pet"),
                    task.title,
                    entry["duration_mins"],
                    task.priority,
                )
            )
    else:
        st.info("No tasks were scheduled.")

    if daily_plan["skipped_tasks"]:
        st.markdown("#### Skipped tasks")
        for entry in daily_plan["skipped_tasks"]:
            task = entry["task"]
            st.write(
                "{}: {} - {}".format(
                    pet_names_by_task_id.get(id(task), "Unknown pet"),
                    task.title,
                    entry["reason"],
                )
            )

    warnings = daily_plan.get("warnings", [])
    if warnings:
        st.markdown("#### Schedule warnings")
        for warning in warnings:
            st.warning(warning)

    if daily_plan["explanations"]:
        st.markdown("#### Plan notes")
        for explanation in daily_plan["explanations"]:
            st.write("- {}".format(explanation))
