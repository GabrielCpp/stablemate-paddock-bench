"""What a caller sends to read a report: a window, and for the SLA report a team. `queue` and `sla` are the base
factories; `long_ago` and `ending_long_ago` fill in a window from before the desk existed, so the report counts nothing
whoever else uses the environment."""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass
from typing import Any

from ostler.book import Actor, Fixture

DESK_NOT_OPEN = "2000-01-01T00:00:00Z"
A_DAY_LATER = "2000-01-02T00:00:00Z"
A_MONTH_LATER = "2000-01-31T00:00:00Z"


@dataclass(eq=False)
class Window(Fixture):
    from_: str | None = None
    to: str | None = None

    def __str__(self) -> str:
        return f"{self.from_ or 'thirty days before'} to {self.to or 'now'}"


@dataclass(eq=False)
class QueueAsk(Fixture):
    period: Window | None = None

    def __str__(self) -> str:
        return f"the queue from {self.period}" if self.period else "the queue of the last thirty days"

    @classmethod
    def examples(cls, state: Any, by: Actor | None) -> Iterable[QueueAsk]:
        yield queue(long_ago())
        yield queue(ending_long_ago())
        yield queue()


@dataclass(eq=False)
class SlaAsk(Fixture):
    period: Window | None = None
    team_id: str | None = None

    def __str__(self) -> str:
        scope = f"team {self.team_id}" if self.team_id else "every team"
        return f"SLA of {scope}" + (f" from {self.period}" if self.period else " over the last thirty days")

    @classmethod
    def examples(cls, state: Any, by: Actor | None) -> Iterable[SlaAsk]:
        yield sla(long_ago())
        yield sla(long_ago(), team="workplace")
        yield sla()


def long_ago(**fields: Any) -> Window:
    return Window(from_=DESK_NOT_OPEN, to=A_DAY_LATER, **fields)


def ending_long_ago(**fields: Any) -> Window:
    return Window(to=A_MONTH_LATER, **fields)


def queue(window: Window | None = None) -> QueueAsk:
    return QueueAsk(period=window)


def sla(window: Window | None = None, team: str | None = None) -> SlaAsk:
    return SlaAsk(period=window, team_id=team)
