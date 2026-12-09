from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, timedelta
from typing import Dict, List, Optional, Tuple


_WEEKDAYS = {
    "mon": "monday",
    "tue": "tuesday",
    "wed": "wednesday",
    "thu": "thursday",
    "fri": "friday",
    "sat": "saturday",
    "sun": "sunday",
}


def _normalize_weekday(value: str) -> Optional[str]:
    """Return a full weekday name for a weekday name or abbreviation."""
    normalized = value.strip().casefold()
    if normalized in _WEEKDAYS.values():
        return normalized
    return _WEEKDAYS.get(normalized)


def _parse_calendar_date(value: str) -> Optional[date]:
    """Parse an ISO calendar date, returning None when value is not one."""
    try:
        return date.fromisoformat(value.strip())
    except ValueError:
        return None


def _parse_clock_time(value: str) -> Optional[int]:
    """Convert a 24-hour HH:MM string to minutes after midnight."""
    if not isinstance(value, str):
        return None

    parts = value.strip().split(":")
    if len(parts) != 2 or any(len(part) != 2 or not part.isdigit() for part in parts):
        return None

    hour, minute = (int(part) for part in parts)
    if hour > 23 or minute > 59:
        return None
    return hour * 60 + minute


def _format_clock_time(minutes: int) -> str:
    """Format minutes after midnight as a 24-hour HH:MM string."""
    return "{:02d}:{:02d}".format(minutes // 60, minutes % 60)


def _find_next_slot(
    preferred_start: int,
    duration: int,
    appointments: List[Dict[str, object]],
) -> Optional[int]:
    """Find the earliest free slot at or after preferred_start."""
    candidate = preferred_start
    if duration == 0:
        return candidate

    for appointment in sorted(
        appointments, key=lambda item: int(item["start_minute"])
    ):
        appointment_start = int(appointment["start_minute"])
        appointment_end = int(appointment["end_minute"])
        if candidate + duration <= appointment_start:
            break
        if candidate < appointment_end:
            candidate = appointment_end
        if candidate + duration > 24 * 60:
            return None

    if candidate + duration > 24 * 60:
        return None
    return candidate


@dataclass
class Task:
    """A single care task and its recurrence and scheduling preferences."""

    title: str
    duration_mins: int
    priority: str
    preferred_time: str
    frequency: str
    completed: bool
    due_date: Optional[date] = field(default=None, init=False, repr=False, compare=False)
    next_occurrence: Optional[Task] = field(
        default=None, init=False, repr=False, compare=False
    )

    def mark_complete(self) -> None:
        """Mark complete and store the next daily or weekly occurrence."""
        if self.completed:
            return

        self.completed = True
        self.next_occurrence = None

        recurrence = self.frequency.strip().casefold()
        if recurrence in {"daily", "every day", "everyday"}:
            days_until_next = 1
        elif recurrence == "weekly" or recurrence.startswith("weekly:"):
            days_until_next = 7
        else:
            return

        next_task = Task(
            title=self.title,
            duration_mins=self.duration_mins,
            priority=self.priority,
            preferred_time=self.preferred_time,
            frequency=self.frequency,
            completed=False,
        )
        next_task.due_date = date.today() + timedelta(days=days_until_next)
        self.next_occurrence = next_task

    def matches_day(self, day: str) -> bool:
        """Check whether recurrence and due date make this task apply on day."""
        if not day.strip():
            return False

        requested_date = _parse_calendar_date(day)
        normalized_day = (
            requested_date.strftime("%A").casefold()
            if requested_date is not None
            else _normalize_weekday(day)
        )
        if self.due_date is not None:
            if requested_date is not None:
                if requested_date < self.due_date:
                    return False
                if requested_date == self.due_date:
                    return True
            elif normalized_day == self.due_date.strftime("%A").casefold():
                return True
            else:
                return False

        recurrence = self.frequency.strip().casefold()
        if recurrence in {"daily", "every day", "everyday"}:
            return True

        if normalized_day is None:
            return False

        prefix, separator, configured_day = recurrence.partition(":")
        if prefix != "weekly":
            return False

        weekly_day = (
            _normalize_weekday(configured_day) if separator else "monday"
        )
        return weekly_day is not None and normalized_day == weekly_day

    def priority_rank(self) -> int:
        """Return a sort rank: high (1), medium (2), low (3), unknown (4)."""
        return {
            "high": 1,
            "medium": 2,
            "low": 3,
        }.get(self.priority.strip().casefold(), 4)


@dataclass
class Pet:
    """A pet and the care tasks associated with it."""

    name: str
    species: str
    age: int
    tasks: List[Task] = field(default_factory=list)

    def add_task(self, task: Task) -> None:
        """Add a task to this pet."""
        self.tasks.append(task)

    def edit_task(self, title: str, /, **updates: object) -> bool:
        """Update valid fields on the first task matching title."""
        task = next(
            (
                item
                for item in self.tasks
                if item.title.strip().casefold() == title.strip().casefold()
            ),
            None,
        )
        if task is None:
            return False

        expected_types = {
            "title": str,
            "duration_mins": int,
            "priority": str,
            "preferred_time": str,
            "frequency": str,
            "completed": bool,
        }
        for attribute, value in updates.items():
            expected_type = expected_types.get(attribute)
            if expected_type is None or not isinstance(value, expected_type):
                return False
            if attribute == "duration_mins" and (
                isinstance(value, bool) or value < 0
            ):
                return False
            if attribute == "title" and not value.strip():
                return False

        for attribute, value in updates.items():
            setattr(task, attribute, value)
        return True

    def remove_task(self, title: str) -> bool:
        """Remove the first task whose title matches; return whether found."""
        normalized_title = title.strip().casefold()
        for index, task in enumerate(self.tasks):
            if task.title.strip().casefold() == normalized_title:
                del self.tasks[index]
                return True
        return False


class Owner:
    """An owner, their pets, preferences, and daily time budget."""

    def __init__(
        self,
        name: str,
        available_minutes: int,
        preferences: Optional[Dict[str, object]] = None,
        pets: Optional[List[Pet]] = None,
    ) -> None:
        """Create an owner with independent defaults for preferences and pets."""
        self.name = name
        self.available_minutes = available_minutes
        self.preferences = preferences if preferences is not None else {}
        self.pets = pets if pets is not None else []

    def add_pet(self, pet: Pet) -> None:
        """Add a pet to this owner."""
        self.pets.append(pet)

    def remove_pet(self, pet_name: str) -> bool:
        """Remove the first pet with this name; return whether found."""
        normalized_name = pet_name.strip().casefold()
        for index, pet in enumerate(self.pets):
            if pet.name.strip().casefold() == normalized_name:
                del self.pets[index]
                return True
        return False

    def get_all_tasks(self) -> List[Task]:
        """Return all tasks across the owner's pets in pet/task order."""
        return [task for pet in self.pets for task in pet.tasks]

    def filter_tasks(
        self,
        completion_status: str = "all",
        pet_name: Optional[str] = None,
    ) -> List[Task]:
        """Filter this owner's tasks by completion status and optional pet name."""
        normalized_status = completion_status.strip().casefold()
        if normalized_status not in {"completed", "incomplete", "all"}:
            raise ValueError(
                "completion_status must be 'completed', 'incomplete', or 'all'."
            )

        normalized_pet_name = (
            pet_name.strip().casefold() if pet_name is not None else None
        )
        return [
            task
            for pet in self.pets
            if normalized_pet_name is None
            or pet.name.strip().casefold() == normalized_pet_name
            for task in pet.tasks
            if normalized_status == "all"
            or task.completed == (normalized_status == "completed")
        ]


class Scheduler:
    """Filter, prioritize, and place pet-care tasks into a daily plan."""

    def __init__(
        self,
        owner: Owner,
        scheduled_tasks: Optional[List[Dict[str, object]]] = None,
        skipped_tasks: Optional[List[Dict[str, object]]] = None,
        explanations: Optional[List[str]] = None,
    ) -> None:
        """Create a scheduler for owner, optionally seeded with plan state."""
        self.owner = owner
        self.scheduled_tasks = list(scheduled_tasks) if scheduled_tasks else []
        self.skipped_tasks = list(skipped_tasks) if skipped_tasks else []
        self.explanations = list(explanations) if explanations else []
        self.warnings = self.detect_conflicts()

    def filter_tasks_for_day(self, tasks: List[Task], day: str) -> List[Task]:
        """Filter out completed tasks and those not recurring on day."""
        return [
            task
            for task in tasks
            if not task.completed and task.matches_day(day)
        ]

    def sort_tasks(self, tasks: List[Task]) -> List[Task]:
        """Sort tasks by priority, duration, and preferred time."""
        def sort_key(task: Task) -> Tuple[int, int, int]:
            """Return the priority, duration, and preferred-time sort key."""
            duration = task.duration_mins
            duration_rank = (
                duration
                if isinstance(duration, int) and not isinstance(duration, bool)
                else 2**31
            )
            preferred_time = _parse_clock_time(task.preferred_time)
            preferred_rank = (
                preferred_time if preferred_time is not None else 24 * 60
            )
            return task.priority_rank(), duration_rank, preferred_rank

        return sorted(tasks, key=sort_key)

    def sort_by_time(self, tasks: List[Task]) -> List[Task]:
        """Sort by valid time or preferred time, placing invalid values last."""
        def time_key(task: Task) -> Tuple[bool, int]:
            """Return the sort key, grouping tasks without a valid time last."""
            for value in (getattr(task, "time", None), task.preferred_time):
                if isinstance(value, str):
                    minutes = _parse_clock_time(value)
                    if minutes is not None:
                        return False, minutes
            return True, 0

        return sorted(tasks, key=lambda task: time_key(task))

    def detect_conflicts(self) -> List[str]:
        """Return warnings for duplicate scheduled start times and malformed entries."""
        if not isinstance(self.scheduled_tasks, list):
            return ["Unable to check conflicts: scheduled_tasks is not a list."]

        pet_names_by_task_id = {
            id(task): pet.name for pet in self.owner.pets for task in pet.tasks
        }
        tasks_by_start: Dict[int, List[str]] = {}
        invalid_entries = 0

        for entry in self.scheduled_tasks:
            if not isinstance(entry, dict):
                invalid_entries += 1
                continue

            task = entry.get("task")
            start_time = entry.get("start_time")
            start_minute = (
                _parse_clock_time(start_time)
                if isinstance(start_time, str)
                else None
            )
            if not isinstance(task, Task) or start_minute is None:
                invalid_entries += 1
                continue

            pet_name = pet_names_by_task_id.get(id(task), "Unknown pet")
            label = "{}: {}".format(pet_name, task.title)
            tasks_by_start.setdefault(start_minute, []).append(label)

        warnings = [
            "Warning: {} has multiple tasks scheduled at the same time: {}.".format(
                _format_clock_time(start_minute), "; ".join(task_labels)
            )
            for start_minute, task_labels in sorted(tasks_by_start.items())
            if len(task_labels) > 1
        ]
        if invalid_entries:
            entry_word = "entry" if invalid_entries == 1 else "entries"
            warnings.append(
                "Could not check {} scheduled {} with missing or invalid task/time data.".format(
                    invalid_entries, entry_word
                )
            )
        return warnings

    def resolve_conflicts(self, tasks: List[Task]) -> List[Dict[str, object]]:
        """Schedule within the time budget, shifting conflicts and recording skips."""
        self.scheduled_tasks = []
        self.skipped_tasks = []
        self.explanations = []
        self.warnings = []

        available = self.owner.available_minutes
        if not isinstance(available, int) or isinstance(available, bool):
            budget = 0
            self.explanations.append(
                "The available-minute budget is invalid; treated as 0 minutes."
            )
        else:
            budget = max(0, available)
            if available < 0:
                self.explanations.append(
                    "The available-minute budget is negative; treated as 0 minutes."
                )

        used_minutes = 0
        for task in self.sort_tasks(tasks):
            duration = task.duration_mins
            if not isinstance(duration, int) or isinstance(duration, bool) or duration < 0:
                self._skip(task, "duration_mins must be a non-negative integer.")
                continue

            remaining = budget - used_minutes
            if duration > remaining:
                self._skip(
                    task,
                    "Needs {} minutes, but only {} available minutes remain.".format(
                        duration, remaining
                    ),
                )
                continue

            preferred_start = _parse_clock_time(task.preferred_time)
            has_valid_preference = preferred_start is not None
            if preferred_start is None:
                preferred_start = 9 * 60

            start = _find_next_slot(
                preferred_start, duration, self.scheduled_tasks
            )
            if start is None:
                self._skip(
                    task,
                    "No free time slot remains before the end of the day.",
                )
                continue

            end = start + duration
            entry: Dict[str, object] = {
                "task": task,
                "start_time": _format_clock_time(start),
                "end_time": _format_clock_time(end),
                "duration_mins": duration,
                "start_minute": start,
                "end_minute": end,
            }
            self.scheduled_tasks.append(entry)
            used_minutes += duration

            if not has_valid_preference:
                reason = "no valid preferred_time; used the 09:00 default"
            elif start != preferred_start:
                reason = "preferred time conflicted; moved to the next free slot"
            else:
                reason = "preferred time was available"
            self.explanations.append(
                "Scheduled '{}' at {} ({}).".format(
                    task.title, entry["start_time"], reason
                )
            )

        self.scheduled_tasks.sort(
            key=lambda entry: int(entry["start_minute"])
        )
        return self.scheduled_tasks

    def _skip(self, task: Task, reason: str) -> None:
        """Record a task and the reason it could not be scheduled."""
        clean_reason = reason.rstrip(".")
        self.skipped_tasks.append({"task": task, "reason": clean_reason + "."})
        self.explanations.append(
            "Skipped '{}': {}.".format(task.title, clean_reason)
        )

    def generate_daily_plan(self, day: str) -> Dict[str, object]:
        """Build a daily plan, including any schedule conflict warnings."""
        self.scheduled_tasks = []
        self.skipped_tasks = []
        self.explanations = []

        tasks = self.owner.get_all_tasks()
        matching_tasks = self.filter_tasks_for_day(tasks, day)
        self.resolve_conflicts(self.sort_tasks(matching_tasks))
        self.warnings = self.detect_conflicts()

        available = self.owner.available_minutes
        budget = (
            max(0, available)
            if isinstance(available, int) and not isinstance(available, bool)
            else 0
        )
        used_minutes = sum(
            int(entry["duration_mins"]) for entry in self.scheduled_tasks
        )
        return {
            "day": day,
            "scheduled_tasks": list(self.scheduled_tasks),
            "skipped_tasks": list(self.skipped_tasks),
            "explanations": list(self.explanations),
            "warnings": list(self.warnings),
            "available_minutes": budget,
            "used_minutes": used_minutes,
        }

    def explain_plan(self) -> str:
        """Summarize scheduled and skipped tasks with warnings and explanations."""
        lines = ["PawPal+ daily plan"]
        if self.scheduled_tasks:
            lines.append("Scheduled tasks:")
            for entry in self.scheduled_tasks:
                task = entry["task"]
                if not isinstance(task, Task):
                    lines.append("  Invalid scheduled-task entry.")
                    continue
                lines.append(
                    "  {}-{}: {} ({} min)".format(
                        entry["start_time"],
                        entry["end_time"],
                        task.title,
                        entry["duration_mins"],
                    )
                )
        else:
            lines.append("No tasks were scheduled.")

        if self.skipped_tasks:
            lines.append("Skipped tasks:")
            for entry in self.skipped_tasks:
                task = entry["task"]
                title = task.title if isinstance(task, Task) else str(task)
                lines.append("  {}: {}".format(title, entry["reason"]))
        else:
            lines.append("No tasks were skipped.")

        if self.warnings:
            lines.append("Warnings:")
            lines.extend("  - " + warning for warning in self.warnings)

        if self.explanations:
            lines.append("Details:")
            lines.extend("  " + explanation for explanation in self.explanations)
        return "\n".join(lines)
