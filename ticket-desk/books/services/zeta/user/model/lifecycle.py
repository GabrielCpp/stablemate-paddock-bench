"""The lifecycle matrices: one for a person's profile, one for a team a cell makes. A profile is
seeded and never made by a call, so its scenes are what a call can change on it: a role, and a
person's notification choices. A team's scenes are none, a team with nobody in it, and a team with a
lead and a member. Each column aims one call at the record in that scene, by the caller it names."""

from __future__ import annotations

from datetime import date
from typing import Callable

from ostler.book import Axes, Scene

from ..endpoints import (
    CreateTeam,
    GetMe,
    GetPreferences,
    GetTeam,
    GetUser,
    ListAgents,
    ListTeams,
    ListUsers,
    SetPreferences,
    SetRole,
    SetTeamMembers,
    UpdateTeam,
)
from ..fixtures import Team, as_role, led_by, myself, nowhere, page, person, quiet, speaking, staffed, team, unnamed
from .cast import ADMIN, ALEX, BLAIR, CASEY, DANA, MORGAN, SEED_TEAMS, SYSTEM, seed_user
from .records import ADMIN as ADMIN_ROLE
from .records import AGENT, CUSTOMER, TeamRecord, UserRecord
from .state import Desk

TODAY = date(2026, 11, 19)
SEEDED_TEAMS = tuple(t.team_id for t in SEED_TEAMS)


def person_state(model: Desk, user: object) -> str:
    assert isinstance(user, UserRecord)
    seed = seed_user(user.sub)
    if user.role != seed.role:
        return "promoted"
    if (user.prefs, user.locale, user.time_zone) != (seed.prefs, seed.locale, seed.time_zone):
        return "tuned"
    return "standing"


def desk_state(model: Desk) -> str:
    marks = {person_state(model, u) for u in model.users}
    return "promoted" if "promoted" in marks else "tuned" if "tuned" in marks else "standing"


PERSON_SCENES = (
    Scene("standing", "every profile holds the role and the choices the seed gave it", lambda today: ()),
    Scene("promoted", "Dana, a customer, has been made an agent", lambda today: (SetRole(as_role("dana", AGENT), by=ADMIN),)),
    Scene("tuned", "Casey turned off the comments of her tickets and chose French in Montreal",
          lambda today: (SetPreferences(quiet("ticket.comment"), by=CASEY),
                         SetPreferences(speaking("fr", "America/Montreal"), by=CASEY))),
)

PERSON_ACTIONS: dict[str, Callable[[Desk], object]] = {
    "read myself, as a customer": lambda m: GetMe(by=CASEY),
    "read myself, as Dana": lambda m: GetMe(by=DANA),
    "read myself, as a service": lambda m: GetMe(by=SYSTEM),
    "read an agent, as a customer": lambda m: GetUser(person("alex"), by=CASEY),
    "read an agent, as Dana": lambda m: GetUser(person("alex"), by=DANA),
    "read a customer, as an agent": lambda m: GetUser(person("casey"), by=ALEX),
    "read a customer, as a service": lambda m: GetUser(person("casey"), by=SYSTEM),
    "read myself by handle in capitals": lambda m: GetUser(person("DANA"), by=DANA),
    "read someone by email in capitals": lambda m: GetUser(person("Morgan@Example.com"), by=ADMIN),
    "read nobody": lambda m: GetUser(person("nobody"), by=ADMIN),
    "read without a sub": lambda m: GetUser(myself(), by=ADMIN),
    "list everyone, as an admin": lambda m: ListUsers(page(100), by=ADMIN),
    "list the agents' profiles, as an admin": lambda m: ListUsers(page(100, role=AGENT), by=ADMIN),
    "list the customers' profiles, as a service": lambda m: ListUsers(page(100, role=CUSTOMER), by=SYSTEM),
    "list everyone, as an agent": lambda m: ListUsers(page(100), by=ALEX),
    "list the agents, as Dana": lambda m: ListAgents(Team(), by=DANA),
    "list the agents, as an agent": lambda m: ListAgents(Team(), by=BLAIR),
    "list the agents of a seeded team's lead's team": lambda m: ListAgents(Team(), by=MORGAN),
    "promote Dana": lambda m: SetRole(as_role("dana", AGENT), by=ADMIN),
    "make Dana a customer": lambda m: SetRole(as_role("dana", CUSTOMER), by=ADMIN),
    "make Alex an admin": lambda m: SetRole(as_role("alex", ADMIN_ROLE), by=ADMIN),
    "promote Dana, as an agent": lambda m: SetRole(as_role("dana", AGENT), by=ALEX),
    "promote Dana, as a service": lambda m: SetRole(as_role("dana", AGENT), by=SYSTEM),
    "give Dana no role": lambda m: SetRole(person("dana"), by=ADMIN),
    "promote nobody": lambda m: SetRole(as_role("nobody", AGENT), by=ADMIN),
    "promote Dana by her handle in capitals": lambda m: SetRole(as_role("DANA", AGENT), by=ADMIN),
    "read my preferences, as Casey": lambda m: GetPreferences(myself(), by=CASEY),
    "read my preferences by my sub, as Casey": lambda m: GetPreferences(person("casey"), by=CASEY),
    "read my preferences, as Dana": lambda m: GetPreferences(myself(), by=DANA),
    "read Casey's preferences, as Dana": lambda m: GetPreferences(person("casey"), by=DANA),
    "read Casey's preferences, as a service": lambda m: GetPreferences(person("casey"), by=SYSTEM),
    "read nobody's preferences, as a service": lambda m: GetPreferences(person("nobody"), by=SYSTEM),
    "read preferences naming nobody, as a service": lambda m: GetPreferences(myself(), by=SYSTEM),
    "turn off a kind, as Casey": lambda m: SetPreferences(quiet("ticket.comment"), by=CASEY),
    "choose a language, as Casey": lambda m: SetPreferences(speaking("de"), by=CASEY),
    "turn off a kind the desk never sends": lambda m: SetPreferences(quiet("ticket.deleted"), by=CASEY),
    "change preferences, as a service": lambda m: SetPreferences(quiet("ticket.comment"), by=SYSTEM),
}


def team_of(model: Desk) -> TeamRecord | None:
    """The team the scene is about: the first one a cell made."""
    return next((t for t in model.teams if t.team_id not in SEEDED_TEAMS), None)


def _on_team(build: Callable[[Team], object]) -> Callable[[Desk], object]:
    """Aim a call at the scene's team, or at a team nobody made where the scene has none."""

    def aim(model: Desk) -> object:
        made = team_of(model)
        return build(Team(team_id=made.team_id) if made else nowhere())

    return aim


def team_state(model: Desk) -> str:
    made = team_of(model)
    return "(none)" if made is None else state_of_team(model, made)


def state_of_team(model: Desk, entity: object) -> str:
    assert isinstance(entity, TeamRecord)
    return "staffed" if entity.member_ids else "bare"


TEAM_SCENES = (
    Scene("(none)", "no team of the cell's is listed", lambda today: ()),
    Scene("bare", "the cell's team 'ops' has no lead and no member", lambda today: (CreateTeam(team("ops"), by=ADMIN),)),
    Scene("staffed", "the cell's team 'ops' is led by Alex, with Blair in it",
          lambda today: (CreateTeam(led_by("alex", member_ids=("blair",)), by=ADMIN),)),
)

TEAM_ACTIONS: dict[str, Callable[[Desk], object]] = {
    "create": lambda m: CreateTeam(team("ops"), by=ADMIN),
    "create, as a service": lambda m: CreateTeam(team("ops"), by=SYSTEM),
    "create another, led by Morgan": lambda m: CreateTeam(led_by("morgan", name="core"), by=ADMIN),
    "create, as an agent": lambda m: CreateTeam(team("core"), by=ALEX),
    "create with a customer in it": lambda m: CreateTeam(staffed("alex", "casey", name="core"), by=ADMIN),
    "create with no name": lambda m: CreateTeam(unnamed(), by=ADMIN),
    "read": _on_team(lambda t: GetTeam(t, by=ALEX)),
    "read, as a customer": _on_team(lambda t: GetTeam(t, by=CASEY)),
    "list, as an agent": lambda m: ListTeams(by=MORGAN),
    "list, as a customer": lambda m: ListTeams(by=DANA),
    "list its agents": _on_team(lambda t: ListAgents(t, by=BLAIR)),
    "rename": _on_team(lambda t: UpdateTeam(t.but(name="core"), by=ADMIN)),
    "rename to spaces": _on_team(lambda t: UpdateTeam(t.but(name="   "), by=ADMIN)),
    "name Morgan its lead": _on_team(lambda t: UpdateTeam(t.but(lead_id="morgan"), by=ADMIN)),
    "name a customer its lead": _on_team(lambda t: UpdateTeam(t.but(lead_id="casey"), by=ADMIN)),
    "rename, as an agent": _on_team(lambda t: UpdateTeam(t.but(name="core"), by=MORGAN)),
    "name Blair and Morgan its members": _on_team(lambda t: SetTeamMembers(t.but(member_ids=("blair", "morgan")), by=ADMIN)),
    "name no member": _on_team(lambda t: SetTeamMembers(t.but(member_ids=()), by=ADMIN)),
    "name a customer a member": _on_team(lambda t: SetTeamMembers(t.but(member_ids=("dana",)), by=ADMIN)),
    "name its members, as an agent": _on_team(lambda t: SetTeamMembers(t.but(member_ids=("blair",)), by=ALEX)),
    "read Alex's profile": lambda m: GetUser(person("alex"), by=ADMIN),
}

MATRICES = (
    Axes[Desk]("person", TODAY, PERSON_SCENES, PERSON_ACTIONS, desk_state, state_of=person_state, entities=lambda m: m.users),
    Axes[Desk]("team", TODAY, TEAM_SCENES, TEAM_ACTIONS, team_state, state_of=state_of_team,
               entities=lambda m: [t for t in m.teams if t.team_id not in SEEDED_TEAMS]),
)
