from pawpal_system import Pet, Task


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
