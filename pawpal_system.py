from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Optional


@dataclass
class Task:
    title: str
    duration_mins: int
    priority: str
    preferred_time: str
    frequency: str
    completed: bool

    def mark_complete(self) -> None:
        pass

    def matches_day(self, day: str) -> bool:
        pass

    def priority_rank(self) -> int:
        pass


@dataclass
class Pet:
    name: str
    species: str
    age: int
    tasks: List[Task] = field(default_factory=list)

    def add_task(self, task: Task) -> None:
        pass

    def edit_task(self, task: Task) -> None:
        pass

    def remove_task(self, task: Task) -> None:
        pass


class Owner:
    def __init__(
        self,
        name: str,
        available_minutes: int,
        preferences: Optional[Dict[str, object]] = None,
        pets: Optional[List[Pet]] = None,
    ) -> None:
        self.name = name
        self.available_minutes = available_minutes
        self.preferences = preferences if preferences is not None else {}
        self.pets = pets if pets is not None else []

    def add_pet(self, pet: Pet) -> None:
        pass

    def remove_pet(self, pet: Pet) -> None:
        pass

    def get_all_tasks(self) -> List[Task]:
        pass


class Scheduler:
    def __init__(
        self,
        owner: Owner,
        scheduled_tasks: Optional[List[Task]] = None,
        skipped_tasks: Optional[List[Task]] = None,
        explanations: Optional[List[str]] = None,
    ) -> None:
        self.owner = owner
        self.scheduled_tasks = (
            scheduled_tasks if scheduled_tasks is not None else []
        )
        self.skipped_tasks = skipped_tasks if skipped_tasks is not None else []
        self.explanations = explanations if explanations is not None else []

    def filter_tasks_for_day(self, day: str) -> List[Task]:
        pass

    def sort_tasks(self) -> None:
        pass

    def resolve_conflicts(self) -> None:
        pass

    def generate_daily_plan(self, day: str) -> List[Task]:
        pass

    def explain_plan(self) -> List[str]:
        pass
