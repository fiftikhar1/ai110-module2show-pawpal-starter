from datetime import date, timedelta

from pawpal_system import Owner, Pet, Scheduler, Task


def make_task(
    title,
    duration_mins=10,
    priority="medium",
    preferred_time="",
    frequency="daily",
    completed=False,
):
    return Task(
        title=title,
        duration_mins=duration_mins,
        priority=priority,
        preferred_time=preferred_time,
        frequency=frequency,
        completed=completed,
    )


def test_task_completion_priority_and_weekly_recurrence():
    task = make_task("Walk", priority=" HIGH ", frequency="weekly:Tuesday")

    assert task.priority_rank() == 1
    assert task.matches_day("tue")
    assert not task.matches_day("Monday")
    task.mark_complete()
    assert task.completed

    default_weekly_task = make_task("Brush", frequency="WEEKLY")
    assert default_weekly_task.matches_day("Monday")
    assert not default_weekly_task.matches_day("Tuesday")
    assert make_task("Feed").matches_day("2026-12-09")


def test_mark_complete_creates_next_daily_occurrence():
    today = date.today()
    task = make_task("Walk", frequency="daily")

    task.mark_complete()

    next_task = task.next_occurrence
    assert task.completed is True
    assert next_task is not None
    assert next_task is not task
    assert next_task.completed is False
    assert next_task.title == task.title
    assert next_task.due_date == today + timedelta(days=1)
    assert next_task.due_date is not None
    assert not next_task.matches_day(today.isoformat())
    assert next_task.matches_day(next_task.due_date.isoformat())


def test_mark_complete_creates_next_weekly_occurrence():
    today = date.today()
    weekday = today.strftime("%A")
    task = make_task("Medication", frequency="weekly:" + weekday)

    task.mark_complete()

    next_task = task.next_occurrence
    assert next_task is not None
    assert next_task.completed is False
    assert next_task.due_date == today + timedelta(days=7)
    assert next_task.due_date is not None
    assert next_task.matches_day(next_task.due_date.isoformat())


def test_pet_edit_is_validated_and_missing_removal_is_safe():
    pet = Pet("Mochi", "cat", 3)
    task = make_task("Brush")
    pet.add_task(task)

    assert pet.edit_task("brush", duration_mins=15, priority="high")
    assert task.duration_mins == 15
    assert task.priority == "high"
    assert not pet.edit_task("Brush", duration_mins=-1, title="Changed")
    assert task.title == "Brush"
    assert task.duration_mins == 15
    assert not pet.remove_task("missing")
    assert pet.remove_task("BRUSH")
    assert pet.tasks == []


def test_owner_flattens_tasks_and_safely_removes_pets():
    first = Pet("Mochi", "cat", 3, tasks=[make_task("Feed")])
    second = Pet("Rex", "dog", 5, tasks=[make_task("Walk")])
    owner = Owner("Jordan", 30, pets=[first, second])

    assert [task.title for task in owner.get_all_tasks()] == ["Feed", "Walk"]
    assert not owner.remove_pet("unknown")
    assert owner.remove_pet("rex")
    assert [pet.name for pet in owner.pets] == ["Mochi"]
    assert Owner("Jordan", 0).get_all_tasks() == []


def test_owner_filters_tasks_by_status_and_pet_name():
    completed_task = make_task("Breakfast", completed=True)
    incomplete_task = make_task("Walk")
    other_pet_task = make_task("Medication")
    owner = Owner(
        "Jordan",
        30,
        pets=[
            Pet("Mochi", "cat", 3, tasks=[completed_task, incomplete_task]),
            Pet("Rex", "dog", 5, tasks=[other_pet_task]),
        ],
    )

    assert owner.filter_tasks("completed") == [completed_task]
    assert owner.filter_tasks("incomplete", "MOCHI") == [incomplete_task]
    assert owner.filter_tasks("all", "rex") == [other_pet_task]
    assert owner.filter_tasks() == [
        completed_task,
        incomplete_task,
        other_pet_task,
    ]


def test_scheduler_resolves_conflicts_by_priority_and_tracks_budget():
    pet = Pet(
        "Mochi",
        "cat",
        3,
        tasks=[
            make_task("Long walk", 30, "high", "09:00"),
            make_task("Medication", 20, "medium", "09:00"),
            make_task("Grooming", 15, "low", "10:00"),
        ],
    )
    scheduler = Scheduler(Owner("Jordan", 60, pets=[pet]))

    plan = scheduler.generate_daily_plan("Wednesday")

    assert [entry["task"].title for entry in plan["scheduled_tasks"]] == [
        "Long walk",
        "Medication",
    ]
    assert [
        (entry["start_time"], entry["end_time"])
        for entry in plan["scheduled_tasks"]
    ] == [("09:00", "09:30"), ("09:30", "09:50")]
    assert plan["skipped_tasks"][0]["task"].title == "Grooming"
    assert "available minutes remain" in plan["skipped_tasks"][0]["reason"]
    assert plan["used_minutes"] == 50
    assert "Skipped tasks:" in scheduler.explain_plan()

    second_plan = scheduler.generate_daily_plan("Wednesday")
    assert len(second_plan["scheduled_tasks"]) == 2
    assert len(scheduler.skipped_tasks) == 1


def test_scheduler_handles_zero_budget_and_empty_owner():
    pet = Pet("Mochi", "cat", 3, tasks=[make_task("Feed", 5)])
    zero_budget_plan = Scheduler(Owner("Jordan", 0, pets=[pet])).generate_daily_plan(
        "Monday"
    )
    empty_plan = Scheduler(Owner("Jordan", 30)).generate_daily_plan("Monday")

    assert zero_budget_plan["scheduled_tasks"] == []
    assert zero_budget_plan["skipped_tasks"][0]["reason"]
    assert empty_plan["scheduled_tasks"] == []
    assert empty_plan["skipped_tasks"] == []


def test_scheduler_uses_default_time_and_fallback_for_unknown_priority():
    pet = Pet(
        "Mochi",
        "cat",
        3,
        tasks=[
            make_task("Unknown", 5, "urgent"),
            make_task("Invalid time", 5, "medium", "not-a-time"),
            make_task("Important", 5, "HIGH", "08:00"),
        ],
    )
    scheduler = Scheduler(Owner("Jordan", 20, pets=[pet]))

    plan = scheduler.generate_daily_plan("Friday")

    assert [
        (entry["task"].title, entry["start_time"])
        for entry in plan["scheduled_tasks"]
    ] == [
        ("Important", "08:00"),
        ("Invalid time", "09:00"),
        ("Unknown", "09:05"),
    ]
    assert any("09:00 default" in note for note in plan["explanations"])


def test_scheduler_sorts_by_time_and_places_invalid_values_last():
    early = make_task("Early", preferred_time="08:15")
    late = make_task("Late", preferred_time="17:45")
    explicit_time = make_task("Explicit", preferred_time="12:00")
    explicit_time.time = "09:30"
    fallback_time = make_task("Fallback", preferred_time="10:30")
    fallback_time.time = "invalid"
    invalid = make_task("Invalid", preferred_time="25:00")
    missing = make_task("Missing", preferred_time="")
    none_time = make_task("None", preferred_time=None)
    none_time.time = None
    scheduler = Scheduler(Owner("Jordan", 30))

    sorted_tasks = scheduler.sort_by_time(
        [late, invalid, missing, none_time, fallback_time, explicit_time, early]
    )

    assert [task.title for task in sorted_tasks] == [
        "Early",
        "Explicit",
        "Fallback",
        "Late",
        "Invalid",
        "Missing",
        "None",
    ]


def test_scheduler_detects_same_time_conflicts_and_reports_malformed_entries():
    mochi_feed = make_task("Feed")
    mochi_medicine = make_task("Medicine")
    rex_walk = make_task("Walk")
    owner = Owner(
        "Jordan",
        60,
        pets=[
            Pet("Mochi", "cat", 3, tasks=[mochi_feed, mochi_medicine]),
            Pet("Rex", "dog", 5, tasks=[rex_walk]),
        ],
    )
    scheduler = Scheduler(
        owner,
        scheduled_tasks=[
            {"task": mochi_feed, "start_time": "08:00"},
            {"task": mochi_medicine, "start_time": "08:00"},
            {"task": rex_walk, "start_time": "08:00"},
            {"task": rex_walk, "start_time": None},
            "malformed entry",
        ],
    )

    warnings = scheduler.detect_conflicts()

    assert len(warnings) == 2
    assert "08:00" in warnings[0]
    assert "Mochi: Feed" in warnings[0]
    assert "Mochi: Medicine" in warnings[0]
    assert "Rex: Walk" in warnings[0]
    assert "2 scheduled entries" in warnings[1]

    plan = Scheduler(owner).generate_daily_plan("Wednesday")
    assert plan["warnings"] == []
