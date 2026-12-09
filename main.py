from typing import Dict

from pawpal_system import Owner, Pet, Scheduler, Task


def main() -> None:
    """Run a small PawPal+ scheduling demo and print its plan."""
    day = "Wednesday"
    owner = Owner(
        name="Jordan",
        available_minutes=55,
        preferences={
            "morning_start": "07:00",
            "weekly_care_day": day,
        },
    )

    mochi = Pet(name="Mochi", species="cat", age=3)
    biscuit = Pet(name="Biscuit", species="dog", age=5)

    mochi.add_task(
        Task(
            title="Medication",
            duration_mins=5,
            priority="high",
            preferred_time="07:30",
            frequency="weekly:Wednesday",
            completed=False,
        )
    )
    mochi.add_task(
        Task(
            title="Breakfast",
            duration_mins=10,
            priority="high",
            preferred_time="07:00",
            frequency="daily",
            completed=False,
        )
    )
    biscuit.add_task(
        Task(
            title="Morning walk",
            duration_mins=30,
            priority="high",
            preferred_time="08:00",
            frequency="daily",
            completed=False,
        )
    )
    biscuit.add_task(
        Task(
            title="Training",
            duration_mins=10,
            priority="medium",
            preferred_time="08:00",
            frequency="daily",
            completed=False,
        )
    )
    biscuit.add_task(
        Task(
            title="Grooming",
            duration_mins=20,
            priority="low",
            preferred_time="09:00",
            frequency="weekly:Wednesday",
            completed=False,
        )
    )

    owner.add_pet(mochi)
    owner.add_pet(biscuit)
    scheduler = Scheduler(owner)
    plan = scheduler.generate_daily_plan(day)
    pet_names_by_task_id: Dict[int, str] = {
        id(task): pet.name for pet in owner.pets for task in pet.tasks
    }

    print("Today's Schedule - {}".format(day))
    print("=" * 60)

    scheduled_entries = plan["scheduled_tasks"]
    if not isinstance(scheduled_entries, list):
        raise TypeError("The daily plan has an invalid scheduled_tasks value.")
    if scheduled_entries:
        for entry in scheduled_entries:
            if not isinstance(entry, dict):
                raise TypeError("The daily plan contains an invalid task entry.")
            task = entry.get("task")
            if not isinstance(task, Task):
                raise TypeError("A scheduled entry is missing its Task.")
            start_time = entry.get("start_time")
            end_time = entry.get("end_time")
            duration = entry.get("duration_mins")
            if not isinstance(start_time, str) or not isinstance(end_time, str):
                raise TypeError("A scheduled entry is missing its time slot.")
            if not isinstance(duration, int):
                raise TypeError("A scheduled entry has an invalid duration.")

            pet_name = pet_names_by_task_id.get(id(task), "Unknown pet")
            print(
                "  {}-{} | {}: {} | {} min | priority: {}".format(
                    start_time,
                    end_time,
                    pet_name,
                    task.title,
                    duration,
                    task.priority,
                )
            )
    else:
        print("  No tasks scheduled.")

    skipped_entries = plan["skipped_tasks"]
    if not isinstance(skipped_entries, list):
        raise TypeError("The daily plan has an invalid skipped_tasks value.")
    print("\nSkipped tasks:")
    if skipped_entries:
        for entry in skipped_entries:
            if not isinstance(entry, dict):
                raise TypeError("The daily plan contains an invalid skipped entry.")
            task = entry.get("task")
            reason = entry.get("reason")
            if not isinstance(task, Task) or not isinstance(reason, str):
                raise TypeError("A skipped entry is missing its task or reason.")
            pet_name = pet_names_by_task_id.get(id(task), "Unknown pet")
            print("  {}: {} - {}".format(pet_name, task.title, reason))
    else:
        print("  None")

    explanations = plan["explanations"]
    if not isinstance(explanations, list):
        raise TypeError("The daily plan has an invalid explanations value.")
    if explanations:
        print("\nPlan notes:")
        for explanation in explanations:
            if not isinstance(explanation, str):
                raise TypeError("The daily plan contains an invalid explanation.")
            print("  - {}".format(explanation))


if __name__ == "__main__":
    main()
