from datetime import date, timedelta

from pawpal_system import Owner, Pet, Scheduler, Task


def _make_task(title, duration_mins=10, preferred_time="09:00", frequency="daily"):
    return Task(
        title=title,
        duration_mins=duration_mins,
        priority="medium",
        preferred_time=preferred_time,
        frequency=frequency,
        completed=False,
    )


def test_mark_complete_sets_task_completed():
    task = Task(
        title="Evening walk",
        duration_mins=20,
        priority="medium",
        preferred_time="18:00",
        frequency="daily",
        completed=False,
    )

    task.mark_complete()

    assert task.completed is True


def test_add_task_appends_task_to_pet():
    pet = Pet(name="Mochi", species="cat", age=3)
    task = Task(
        title="Dinner",
        duration_mins=10,
        priority="high",
        preferred_time="17:00",
        frequency="daily",
        completed=False,
    )

    pet.add_task(task)

    assert len(pet.tasks) == 1
    assert pet.tasks[0] is task


def test_sort_by_time_orders_valid_times_and_places_invalid_times_last():
    late = _make_task("Late", preferred_time="10:00")
    invalid = _make_task("Invalid", preferred_time="25:00")
    missing = _make_task("Missing", preferred_time="")
    early = _make_task("Early", preferred_time="08:15")
    scheduler = Scheduler(Owner("Jordan", 60))

    sorted_tasks = scheduler.sort_by_time([late, invalid, missing, early])

    assert [task.title for task in sorted_tasks] == [
        "Early",
        "Late",
        "Invalid",
        "Missing",
    ]


def test_marking_daily_task_complete_creates_next_day_occurrence():
    today = date.today()
    task = _make_task("Walk", frequency="daily")

    task.mark_complete()

    assert task.completed is True
    assert task.next_occurrence is not None
    assert task.next_occurrence is not task
    assert task.next_occurrence.completed is False
    assert task.next_occurrence.due_date == today + timedelta(days=1)


def test_detect_conflicts_flags_tasks_with_same_start_time():
    first = _make_task("Feed")
    second = _make_task("Medication")
    owner = Owner(
        "Jordan",
        60,
        pets=[Pet("Mochi", "cat", 3, tasks=[first, second])],
    )
    scheduler = Scheduler(
        owner,
        scheduled_tasks=[
            {"task": first, "start_time": "08:00"},
            {"task": second, "start_time": "08:00"},
        ],
    )

    warnings = scheduler.detect_conflicts()

    assert len(warnings) == 1
    assert "08:00" in warnings[0]
    assert "Feed" in warnings[0]
    assert "Medication" in warnings[0]


def test_daily_plan_for_pet_with_no_tasks_is_empty():
    pet = Pet("Mochi", "cat", 3)
    plan = Scheduler(Owner("Jordan", 30, pets=[pet])).generate_daily_plan("Monday")

    assert plan["scheduled_tasks"] == []
    assert plan["skipped_tasks"] == []
    assert plan["used_minutes"] == 0


def test_daily_plan_skips_task_that_exceeds_available_minutes():
    fits = _make_task("Feed", duration_mins=10, preferred_time="08:00")
    too_long = _make_task("Walk", duration_mins=15, preferred_time="09:00")
    pet = Pet("Mochi", "cat", 3, tasks=[fits, too_long])

    plan = Scheduler(Owner("Jordan", 10, pets=[pet])).generate_daily_plan("Monday")

    assert [entry["task"] for entry in plan["scheduled_tasks"]] == [fits]
    assert [entry["task"] for entry in plan["skipped_tasks"]] == [too_long]
    assert plan["used_minutes"] == 10
    assert "available minutes remain" in plan["skipped_tasks"][0]["reason"]
