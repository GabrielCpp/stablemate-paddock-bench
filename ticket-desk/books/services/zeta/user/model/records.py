"""What the user service keeps: one profile per person who signed in, and the teams agents work in.
A profile holds the role that decides what its owner may do, the team it sits in and the
notification choices its owner made. A team holds its name, its lead and its members. The
service derives a team's id from its name, so a team is known by the name it was given.

The answers the service gives are views of these records: a profile with the email and the
phone the caller may see, a team, a page of profiles and a person's effective preferences."""

from __future__ import annotations

from dataclasses import dataclass
from typing import ClassVar

CUSTOMER = "USER_ROLE_CUSTOMER"
AGENT = "USER_ROLE_AGENT"
ADMIN = "USER_ROLE_ADMIN"
UNSPECIFIED = "USER_ROLE_UNSPECIFIED"
ROLES = (UNSPECIFIED, CUSTOMER, AGENT, ADMIN)
STAFF = (AGENT, ADMIN)

KINDS = (
    "ticket.assigned",
    "ticket.status",
    "ticket.comment",
    "ticket.mention",
    "sla.breach_warning",
    "sla.breached",
    "asset.assigned",
    "report.ready",
)
DEFAULT_LOCALE = "en"
DEFAULT_TIME_ZONE = "Europe/Paris"
TEAM_NAME_MAX = 80
TEAM_ID_MIN = 2
TEAM_ID_CHARS = "abcdefghijklmnopqrstuvwxyz0123456789"
STAMPED = "(stamped by the service)"


@dataclass(frozen=True)
class KindPref:
    """One notification kind as a person chose it. In-app delivery is always on."""

    kind: str
    push: bool
    sms: bool
    in_app: bool = True


def default_prefs(role: str) -> tuple[KindPref, ...]:
    """Every kind pushes and shows in the app. A customer is also texted about their tickets."""
    return tuple(KindPref(kind, True, role == CUSTOMER and kind.startswith("ticket."), True) for kind in KINDS)


def merge_prefs(current: tuple[KindPref, ...], updates: tuple[KindPref, ...]) -> tuple[KindPref, ...]:
    """The choices kept after an update: each kind sent replaces the one kept, sorted by kind."""
    by_kind = {p.kind: p for p in current}
    for p in updates:
        by_kind[p.kind] = KindPref(p.kind, p.push, p.sms, True)
    return tuple(sorted(by_kind.values(), key=lambda p: p.kind))


@dataclass(frozen=True)
class UserRecord:
    """A person's profile, made the first time they call the service and kept by their sub."""

    sub: str
    email: str
    name: str
    phone: str
    role: str
    team_id: str = ""
    is_team_lead: bool = False
    locale: str = ""
    time_zone: str = ""
    prefs: tuple[KindPref, ...] = ()

    source: ClassVar[tuple[str, ...]] = (
        "user/domain/user.go::User",
        "user/domain/user.go::NewUser",
        "user/domain/user.go::DisplayName",
        "user/domain/user.go::User.Reindex",
        "user/domain/user.go::User.Staff",
        "user/domain/user.go::ValidRole",
        "user/store/store.go::UserSpec",
        "user/store/store.go::New",
        "user/app/seed.go::Container.Seed",
        "user/app/commands.go::NewRootCmd",
    )

    def __str__(self) -> str:
        return self.sub

    @property
    def staff(self) -> bool:
        return self.role in STAFF

    def effective_prefs(self) -> tuple[KindPref, ...]:
        """The defaults of the person's role, with each kind they chose put in its place."""
        stored = {p.kind: p for p in self.prefs}
        return tuple(KindPref(d.kind, stored[d.kind].push, stored[d.kind].sms, True) if d.kind in stored else d
                     for d in default_prefs(self.role))


@dataclass(frozen=True)
class TeamRecord:
    """A team of agents. Its id is its name in lower case, words joined by dashes."""

    team_id: str
    name: str
    lead_id: str = ""
    member_ids: tuple[str, ...] = ()

    source: ClassVar[tuple[str, ...]] = (
        "user/domain/user.go::Team",
        "user/domain/user.go::NewTeam",
        "user/domain/user.go::TeamID",
        "user/domain/user.go::ValidTeamName",
        "user/domain/user.go::Add",
        "user/domain/user.go::Remove",
        "user/domain/user.go::Unique",
        "user/store/store.go::TeamSpec",
    )

    def __str__(self) -> str:
        return self.team_id

    @property
    def id(self) -> str:
        """The team's id as the service names it in every answer."""
        return self.team_id


def team_id_of(name: str | None) -> str:
    """The id the service gives a team: its name trimmed and lowered, each run of other characters a dash."""
    out: list[str] = []
    last_separator = True
    for ch in (name or "").strip().lower():
        if ch in TEAM_ID_CHARS:
            out.append(ch)
            last_separator = False
        elif not last_separator:
            out.append("-")
            last_separator = True
    return "".join(out).strip("-")


def valid_team_name(name: str | None) -> bool:
    trimmed = (name or "").strip()
    return len(team_id_of(trimmed)) >= TEAM_ID_MIN and len(trimmed) <= TEAM_NAME_MAX


def unique(items: tuple[str, ...] | list[str] | None) -> tuple[str, ...]:
    """The items in order, each once, blanks dropped."""
    out: list[str] = []
    for item in items or ():
        if item and item not in out:
            out.append(item)
    return tuple(out)


def add(items: tuple[str, ...], item: str) -> tuple[str, ...]:
    return items if item in items else (*items, item)


@dataclass(frozen=True)
class UserView:
    """A profile as an answer shows it. A field the caller may not see is empty."""

    sub: str
    email: str
    name: str
    phone: str
    role: str
    team_id: str
    is_team_lead: bool
    created_at: str = STAMPED


def view(user: UserRecord, email: bool, phone: bool) -> UserView:
    return UserView(user.sub, user.email if email else "", user.name, user.phone if phone else "", user.role,
                    user.team_id, user.is_team_lead)


@dataclass(frozen=True)
class UserPage:
    users: tuple[UserView, ...]
    next_page_token: str


@dataclass(frozen=True)
class AgentList:
    agents: tuple[UserView, ...]


@dataclass(frozen=True)
class TeamView:
    id: str
    name: str
    lead_id: str
    member_ids: tuple[str, ...]


def team_view(team: TeamRecord) -> TeamView:
    return TeamView(team.team_id, team.name, team.lead_id, team.member_ids)


@dataclass(frozen=True)
class TeamList:
    teams: tuple[TeamView, ...]


@dataclass(frozen=True)
class KindView:
    kind: str
    push: bool
    sms: bool
    in_app: bool


@dataclass(frozen=True)
class PreferencesView:
    kinds: tuple[KindView, ...]
    locale: str
    time_zone: str


def preferences_view(user: UserRecord) -> PreferencesView:
    return PreferencesView(
        tuple(KindView(p.kind, p.push, p.sms, p.in_app) for p in user.effective_prefs()),
        user.locale or DEFAULT_LOCALE,
        user.time_zone or DEFAULT_TIME_ZONE,
    )
