"""What a caller sends about policies: a policy named by its category and priority, and the terms an admin writes."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Iterable

from ostler.book import Actor, Fixture

from ..model.records import SEEDED_POLICIES


@dataclass(eq=False)
class PolicyName(Fixture):
    category: str | None = None
    priority: str | None = None

    def __str__(self) -> str:
        return f"{self.category}/{self.priority}"

    @classmethod
    def examples(cls, state: Any, by: Actor | None) -> Iterable[PolicyName]:
        return tuple(PolicyName(p.category, p.priority) for p in state.listed_policies()) or (named("hardware", "normal"),)


@dataclass(eq=False)
class Terms(Fixture):
    category: str | None = None
    priority: str | None = None
    first_response_minutes: int | None = None
    resolution_minutes: int | None = None
    notify_team_lead: bool | None = None
    raise_priority: bool | None = None

    def __str__(self) -> str:
        return f"{self.category}/{self.priority} {self.first_response_minutes}/{self.resolution_minutes}"


@dataclass(eq=False)
class PolicyChange(Fixture):
    policy: Terms = field(default_factory=Terms)

    def __str__(self) -> str:
        return str(self.policy)

    @classmethod
    def examples(cls, state: Any, by: Actor | None) -> Iterable[PolicyChange]:
        return (terms("hardware", "normal", 120, 960), terms("hardware", "high", 45, 300))


def named(category: str, priority: str) -> PolicyName:
    return PolicyName(category=category, priority=priority)


def terms(category: str, priority: str, first: int, resolution: int, notify_team_lead: bool = True,
          raise_priority: bool = True) -> PolicyChange:
    """The terms an admin writes for one category and priority."""
    return PolicyChange(Terms(category=category, priority=priority, first_response_minutes=first,
                              resolution_minutes=resolution, notify_team_lead=notify_team_lead,
                              raise_priority=raise_priority))


def as_seeded(category: str, priority: str) -> PolicyChange:
    """The terms the seed wrote for a seeded policy, to put it back."""
    seeded = next(p for p in SEEDED_POLICIES if p.category == category and p.priority == priority)
    return terms(category, priority, seeded.first_response_minutes, seeded.resolution_minutes,
                 seeded.notify_team_lead, seeded.raise_priority)


ADDED = (("hardware", "high"),)
"""The pairs no seed writes and a play adds a policy for. The surface removes each before a cell, since only a play
adds them."""
