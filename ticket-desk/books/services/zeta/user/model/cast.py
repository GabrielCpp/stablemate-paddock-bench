"""Who calls the user service. The identity provider of the stack knows six people and no other,
so every actor is a standing account the seed made: two customers, three agents and one admin.
A seventh caller is another service of the desk, which presents the shared service token and
is no person at all.

What an account may do is read from its stored profile, never from the actor: an admin who
makes Dana an agent lets Dana read the teams on her next call."""

from __future__ import annotations

from ostler.book import Actor

from .records import ADMIN as ADMIN_ROLE
from .records import AGENT, CUSTOMER, DEFAULT_LOCALE, DEFAULT_TIME_ZONE, TeamRecord, UserRecord, default_prefs

ADMIN = Actor("admin")
ALEX = Actor("alex")
BLAIR = Actor("blair")
MORGAN = Actor("morgan")
CASEY = Actor("casey")
DANA = Actor("dana")
SYSTEM = Actor("svc")

PEOPLE = (ADMIN, ALEX, BLAIR, MORGAN, CASEY, DANA)
CAST = (*PEOPLE, SYSTEM)

WORKPLACE = "workplace"
NETWORK = "network"


def _seeded(sub: str, name: str, phone: str, role: str, team: str = "", lead: bool = False) -> UserRecord:
    """A seeded profile with every notification kind written out at the defaults of its role, as the
    surface leaves it before each cell."""
    return UserRecord(sub, f"{sub}@example.com", name, phone, role, team, lead, DEFAULT_LOCALE, DEFAULT_TIME_ZONE,
                      tuple(sorted(default_prefs(role), key=lambda p: p.kind)))


SEED_USERS = (
    _seeded("casey", "Casey Customer", "+15550100001", CUSTOMER),
    _seeded("dana", "Dana Customer", "+15550100002", CUSTOMER),
    _seeded("alex", "Alex Agent", "+15550100003", AGENT, WORKPLACE),
    _seeded("blair", "Blair Agent", "+15550100004", AGENT, NETWORK, True),
    _seeded("morgan", "Morgan Lead", "+15550100005", AGENT, WORKPLACE, True),
    _seeded("admin", "Ada Admin", "+15550100006", ADMIN_ROLE),
)

SEED_TEAMS = (
    TeamRecord(WORKPLACE, "Workplace", "morgan", ("alex", "morgan")),
    TeamRecord(NETWORK, "Network", "blair", ("blair",)),
)


def seed_user(sub: str) -> UserRecord:
    return next(u for u in SEED_USERS if u.sub == sub)
