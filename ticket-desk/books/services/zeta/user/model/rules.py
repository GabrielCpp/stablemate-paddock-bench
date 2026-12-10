"""What the user service refuses, in its own words. Every call needs a credential. Who may do what
is read from the caller's stored role: the desk's own services, which present the service token,
may do everything an admin may and have no profile of their own."""

from __future__ import annotations

from typing import Any

from ostler.book import Actor, Code, Rule

from ..fixtures import Page, Person, Prefs, Team
from .records import ADMIN, KINDS, STAFF, UNSPECIFIED, UserRecord, add, team_id_of, unique, valid_team_name
from .tokens import offset_of

SERVICE = "svc"


def is_service(by: Actor | None) -> bool:
    return by is not None and by.handle == SERVICE


def profile(s: Any, by: Actor | None) -> UserRecord | None:
    if by is None or is_service(by):
        return None
    return s.users.get(by.handle)


def is_admin(s: Any, by: Actor | None) -> bool:
    user = profile(s, by)
    return is_service(by) or (user is not None and user.role == ADMIN)


def is_staff(s: Any, by: Actor | None) -> bool:
    user = profile(s, by)
    return is_service(by) or (user is not None and user.role in STAFF)


def lookup(s: Any, sub: str | None) -> UserRecord | None:
    """A person by their sub, else by the handle before the @ of their email, else by their email."""
    if not sub:
        return None
    found = s.users.get(sub)
    if found is not None:
        return found
    if "@" not in sub:
        return next((u for u in s.users if u.email.startswith(sub.lower() + "@")), None)
    return next((u for u in s.users if u.email == sub.lower()), None)


signed_out = Rule[Any, Any](
    "missing credentials",
    lambda call, s, by: by is None,
    Code.UNAUTHENTICATED,
    why="every call of the desk carries the caller's identity, and the service refuses a call that brings none",
)

admins_only = Rule[Any, Any](
    "this action is for admins",
    lambda a, s, by: not is_admin(s, by),
    Code.PERMISSION_DENIED,
    why="listing every profile, changing a role and shaping teams decide who may see and work tickets, so only an admin or a service of the desk may",
)

agents_only = Rule[Any, Any](
    "this action is for agents",
    lambda a, s, by: not is_staff(s, by),
    Code.PERMISSION_DENIED,
    why="the agents and the teams are the desk's own organisation, which a customer has no need to read",
)

no_profile = Rule[Any, Any](
    "a service has no profile",
    lambda a, s, by: is_service(by),
    Code.INVALID_ARGUMENT,
    why="the service token stands for a program, not a person, so there is no profile to show it",
)

sub_required = Rule[Person, Any]("sub is required", lambda a, s, by: not a.sub, Code.INVALID_ARGUMENT)

nobody_goes_by_it = Rule[Person, Any](
    "user {sub} not found",
    lambda a, s, by: lookup(s, a.sub) is None,
    Code.NOT_FOUND,
    why="a person is found by their sub, by the handle their email starts with, or by their email; a text that names none of these names nobody",
)

role_required = Rule[Person, Any](
    "role must be customer, agent or admin",
    lambda a, s, by: a.role in (None, UNSPECIFIED),
    Code.INVALID_ARGUMENT,
)

no_such_user = Rule[Person, Any](
    "user {sub} not found",
    lambda a, s, by: (a.sub or "") not in s.users,
    Code.NOT_FOUND,
    why="a role is changed on the exact sub only, so a handle or an email that would find the person in a lookup is not enough",
)

bad_page_token = Rule[Page, Any](
    "invalid page token",
    lambda a, s, by: offset_of(a.page_token) is None,
    Code.INVALID_ARGUMENT,
    why="a page resumes from the token the page before it returned, so any other text is a mistake the caller made",
)

team_name_required = Rule[Team, Any](
    "team name is required",
    lambda a, s, by: not valid_team_name(a.name),
    Code.INVALID_ARGUMENT,
    why="the team's id is made from its name, so a name needs two letters or digits, and it fits on a screen in 80 characters",
)

team_name_invalid = Rule[Team, Any](
    "team name is invalid",
    lambda a, s, by: bool(a.name) and not valid_team_name(a.name),
    Code.INVALID_ARGUMENT,
    why="a rename keeps the name's rules; an empty name leaves the name as it was",
)

no_such_team = Rule[Team, Any]("team {team_id} not found", lambda a, s, by: (a.team_id or "") not in s.teams, Code.NOT_FOUND)

team_exists = Rule[Team, Any](
    "already exists",
    lambda a, s, by: team_id_of(a.name) in s.teams,
    Code.FAILED_PRECONDITION,
    why="two names that make the same id are one team, and the first one keeps it",
)


def _stray(a: Team, s: Any, members: tuple[str, ...]) -> bool:
    """The first member who is not an agent or an admin, kept on the request for the message to name."""
    for sub in members:
        user = s.users.get(sub)
        if user is None or not user.staff:
            a.stray = sub
            return True
    return False


def created_members(a: Team) -> tuple[str, ...]:
    members = unique(a.member_ids)
    return add(members, a.lead_id) if a.lead_id else members


def updated_members(a: Team, s: Any) -> tuple[str, ...]:
    current = s.teams[a.team_id].member_ids
    return add(current, a.lead_id) if a.lead_id else current


def set_members(a: Team, s: Any) -> tuple[str, ...]:
    lead = s.teams[a.team_id].lead_id
    members = unique(a.member_ids)
    return add(members, lead) if lead else members


AGENTS_ONLY_WHY = "a team is where agents pick up tickets, so every member, the lead included, must be an agent or an admin"

stray_in_new_team = Rule[Team, Any]("{stray} is not an agent", lambda a, s, by: _stray(a, s, created_members(a)),
                                    Code.INVALID_ARGUMENT, why=AGENTS_ONLY_WHY)
stray_lead = Rule[Team, Any]("{stray} is not an agent", lambda a, s, by: _stray(a, s, updated_members(a, s)),
                             Code.INVALID_ARGUMENT, why=AGENTS_ONLY_WHY)
stray_member = Rule[Team, Any]("{stray} is not an agent", lambda a, s, by: _stray(a, s, set_members(a, s)),
                               Code.INVALID_ARGUMENT, why=AGENTS_ONLY_WHY)

service_names_nobody = Rule[Person, Any](
    "sub is required",
    lambda a, s, by: is_service(by) and not a.sub,
    Code.INVALID_ARGUMENT,
    why="a service has no preferences of its own, so it must say whose it reads",
)

preferences_private = Rule[Person, Any](
    "preferences are private",
    lambda a, s, by: not is_service(by) and bool(a.sub) and a.sub != by.handle,
    Code.PERMISSION_DENIED,
    why="how a person is told about things is theirs; only the desk's services read another person's, to deliver",
)

no_such_recipient = Rule[Person, Any](
    "user {sub} not found",
    lambda a, s, by: is_service(by) and bool(a.sub) and a.sub not in s.users,
    Code.NOT_FOUND,
)

service_has_no_preferences = Rule[Prefs, Any](
    "a service has no preferences",
    lambda a, s, by: is_service(by),
    Code.INVALID_ARGUMENT,
)

unknown_kind = Rule[Prefs, Any](
    "unknown notification kind",
    lambda a, s, by: any(c.kind not in KINDS for c in ((a.preferences.kinds or ()) if a.preferences else ())),
    Code.INVALID_ARGUMENT,
    why="a choice is kept per kind the desk sends; a kind it never sends would be a choice nobody reads",
)
