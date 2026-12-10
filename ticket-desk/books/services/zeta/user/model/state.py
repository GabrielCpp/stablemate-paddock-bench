"""The user service's state: the profiles of everyone who signed in and the teams. The world is
shared and closed. The identity provider knows six people, so the profiles are exactly the six the
seed made, and the model starts with them and the two seeded teams. A team a cell creates is added
beside them under a name only that cell uses.

The watch reads every profile after each step, as a service of the desk sees them, so a call that
moves an agent between teams or changes a role is seen on the profile it touched."""

from __future__ import annotations

from datetime import date
from typing import Hashable

from ostler.book import Collection, Create, State, Unique

from . import rules
from .cast import SEED_TEAMS, SEED_USERS
from .records import TeamRecord, UserPage, UserRecord, view


def by_name(users: object) -> tuple[UserRecord, ...]:
    return tuple(sorted(users, key=lambda u: u.name.lower()))  # type: ignore[arg-type,attr-defined]


class Desk(State):
    users = Collection(UserRecord, Unique("sub"))
    teams = Collection(TeamRecord, Unique("team_id"))
    rules = (rules.signed_out,)

    def rows(self) -> tuple[UserPage, ...]:
        return (UserPage(tuple(view(u, True, False) for u in by_name(self.users)), ""),)

    def key(self) -> Hashable:
        return (tuple(self.users), tuple(self.teams))


def seeded(today: date) -> Desk:
    """The desk as the seed left it and the surface puts it back before each cell."""
    desk = Desk(today)
    for user in SEED_USERS:
        Create(desk.users, user).apply(desk)
    for team in SEED_TEAMS:
        Create(desk.teams, team).apply(desk)
    return desk
