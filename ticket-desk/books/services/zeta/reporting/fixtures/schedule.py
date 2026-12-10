"""What an admin sends to schedule a report, and to drop one. `yearly` is the base factory: a report that fires once a
year, on the first of January in the early morning UTC, so a schedule a play makes never fires while the play lasts.
The service issues the id; the fixture learns it from the answer."""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass
from typing import Any
from uuid import uuid4

from ostler.book import Actor, Fixture

from ..model.records import KINDS

LEADS = ("morgan",)


@dataclass(eq=False)
class Schedule(Fixture):
    kind: str | None = None
    cron: str | None = None
    recipients: list[str] | None = None
    id: str | None = None

    def __str__(self) -> str:
        return f"{self.kind or '(no kind)'} report at {self.cron!r}"

    @classmethod
    def examples(cls, state: Any, by: Actor | None) -> Iterable[Schedule]:
        for kind in KINDS:
            yield yearly(kind)
        yield yearly("queue", recipients=())
        for kept in state.schedules:
            yield Schedule.of(kept, recipients=list(kept.recipients))


def yearly(kind: str = "queue", hour: int = 6, recipients: tuple[str, ...] = LEADS, **fields: Any) -> Schedule:
    return Schedule(kind=kind, cron=f"0 {hour} 1 1 *", recipients=list(recipients), **fields)


def with_cron(cron: str, kind: str = "queue") -> Schedule:
    return yearly(kind).set(cron=cron)


def unscheduled() -> Schedule:
    """A schedule nobody made: an id the service never issued."""
    return yearly().set(id=str(uuid4()))
