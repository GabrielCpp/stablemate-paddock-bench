"""A team as an admin sends it. The service makes the team's id from its name, so a team written
here never carries an id until it is created; `team` is the base factory and every other function
fills one thing in.

A team name is one word in lower case. The run sends it with a suffix of its own, and the service
makes the id from the name sent, so the id the service answers is the id the book derives."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Iterable

from ostler.book import Actor, Fixture


@dataclass(eq=False)
class Team(Fixture):
    team_id: str | None = None
    name: str | None = None
    lead_id: str | None = None
    member_ids: tuple[str, ...] | None = None
    stray: str = field(default="", repr=False, compare=False)

    def __str__(self) -> str:
        return self.name or self.team_id or "(unnamed team)"

    @classmethod
    def examples(cls, state: Any, by: Actor | None) -> Iterable[Team]:
        made = [Team.of(t) for t in state.teams if t.team_id not in ("workplace", "network")]
        return (*made, team("ops"))


def team(name: str = "ops", **fields: Any) -> Team:
    return Team(name=name, **fields)


def led_by(lead: str, name: str = "ops", **fields: Any) -> Team:
    return team(name, lead_id=lead, **fields)


def staffed(*members: str, name: str = "ops", **fields: Any) -> Team:
    return team(name, member_ids=tuple(members), **fields)


def unnamed(**fields: Any) -> Team:
    return Team(name="", **fields)


def nowhere(**fields: Any) -> Team:
    """A team nobody created: its id names nothing."""
    return Team(team_id="ghost", **fields)
