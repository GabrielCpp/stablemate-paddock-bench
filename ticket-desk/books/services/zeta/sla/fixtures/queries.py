"""What staff ask of the desk as a whole: the timers close to breaching, and how each team kept its targets. Each
asks within a team of the play's own, so it reads only the tickets the play handed to that team."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime, time, timedelta, timezone
from typing import Any, Iterable

from ostler.book import Actor, Fixture


@dataclass(eq=False)
class AtRisk(Fixture):
    within_minutes: int | None = None
    team_id: str | None = None

    def __str__(self) -> str:
        return f"within {self.within_minutes or 60} minutes in {self.team_id or 'every team'}"

    @classmethod
    def examples(cls, state: Any, by: Actor | None) -> Iterable[AtRisk]:
        teams = sorted({t.team_id for t in state.tickets if t.team_id})
        return tuple(AtRisk(within_minutes=WEEK, team_id=team) for team in teams) or (AtRisk(within_minutes=WEEK, team_id="desk"),)


@dataclass(eq=False)
class Attainment(Fixture):
    team_id: str | None = None
    period: str | None = None
    from_: str | None = None
    to: str | None = None

    def __str__(self) -> str:
        return f"{self.team_id or 'every team'} {self.period or ''} {self.from_ or ''}..{self.to or ''}".strip()

    @classmethod
    def examples(cls, state: Any, by: Actor | None) -> Iterable[Attainment]:
        teams = sorted({t.team_id for t in state.tickets if t.team_id})
        return tuple(Attainment(team_id=team) for team in teams) or (Attainment(team_id="desk"),)


WEEK = 7 * 600
"""A window wider than any target a play's ticket is held to."""


def within(minutes: int, team: str | None = None) -> AtRisk:
    return AtRisk(within_minutes=minutes, team_id=team)


def kept_by(team: str, period: str | None = None) -> Attainment:
    return Attainment(team_id=team, period=period)


def instant(day: date, hour: int = 0) -> str:
    return datetime.combine(day, time(hour), tzinfo=timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def between(team: str, start: date, end: date) -> Attainment:
    """Attainment over a window of two instants, midnight at each end, in UTC."""
    return Attainment(team_id=team, from_=instant(start), to=instant(end))


def since(team: str, start: date) -> Attainment:
    return Attainment(team_id=team, from_=instant(start))


def last_month(team: str, today: date) -> Attainment:
    """A window that ended a week before today, which nothing the play stopped falls in."""
    return between(team, today - timedelta(days=37), today - timedelta(days=7))
