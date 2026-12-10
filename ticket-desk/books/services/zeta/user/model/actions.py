"""What the user service does. A read shows a profile, a page of profiles, the agents, a team or a
person's preferences. A write changes a role, shapes a team or keeps a person's notification
choices. Shaping a team also moves each member's profile into it: the member's team and whether
they lead it are written on their profile, and a member taken out of the team leaves it."""

from __future__ import annotations

from dataclasses import replace
from ostler.book import Action, Actor, Create, Show, Transaction, Update

from ..fixtures import Page, Person, Prefs, Team
from . import rules
from .records import (
    AGENT,
    AgentList,
    KindPref,
    TeamList,
    TeamRecord,
    UserPage,
    UserRecord,
    add,
    merge_prefs,
    preferences_view,
    team_id_of,
    team_view,
    view,
)
from .state import Desk, by_name
from .tokens import paged

SERVICE = "user/service/service.go::"
DOMAIN = "user/domain/user.go::"
STORE = "user/store/store.go::"
CALLER = (SERVICE + "Service.Caller", SERVICE + "Service.ensure", SERVICE + "Caller.Staff", SERVICE + "Caller.Admin",
          SERVICE + "Caller.Sub", STORE + "Store.User", STORE + "Store.CreateUser", DOMAIN + "NewUser")


def sync_members(s: Desk, team: TeamRecord, previous: tuple[str, ...]) -> list[Update]:
    """Each member who left the team leaves it on their profile, when the profile still names this team;
    each member gets the team and is its lead exactly when the team names them."""
    changed: dict[str, UserRecord] = {}

    def current(sub: str) -> UserRecord | None:
        return changed.get(sub) or s.users.get(sub)

    for sub in previous:
        if sub in team.member_ids:
            continue
        user = current(sub)
        if user is None or user.team_id != team.team_id:
            continue
        changed[sub] = replace(user, team_id="", is_team_lead=False)
    for sub in team.member_ids:
        user = current(sub)
        if user is None:
            continue
        lead = sub == team.lead_id
        if user.team_id == team.team_id and user.is_team_lead == lead:
            continue
        changed[sub] = replace(user, team_id=team.team_id, is_team_lead=lead)
    return [Update(s.users, sub, user) for sub, user in changed.items()]


class ReadMe(Action[object, Desk]):
    """The caller's own profile, email and phone included."""

    rules = (rules.no_profile,)
    source = (SERVICE + "Service.Me", *CALLER)

    @staticmethod
    def reduce(a: object, s: Desk, by: Actor | None) -> Show:
        assert by is not None
        return Show(view(s.users[by.handle], True, True))


class ReadUser(Action[Person, Desk]):
    """One profile. Staff and the person see the email; only the person and a service see the phone."""

    accept = Person
    rules = (rules.sub_required, rules.nobody_goes_by_it)
    source = (SERVICE + "Service.Get", SERVICE + "Service.lookup", SERVICE + "View", STORE + "Store.ByEmail",
              STORE + "Store.AllUsers", *CALLER)

    @staticmethod
    def reduce(a: Person, s: Desk, by: Actor | None) -> Show:
        user = rules.lookup(s, a.sub)
        assert user is not None and by is not None
        me = by.handle == user.sub
        return Show(view(user, rules.is_staff(s, by) or me, rules.is_service(by) or me))


class ListUsers(Action[Page, Desk]):
    """Every profile, or those of one role, by name, one page at a time."""

    accept = Page
    rules = (rules.admins_only, rules.bad_page_token)
    source = (SERVICE + "Service.List", SERVICE + "Service.requireAdmin", SERVICE + "sortByName", STORE + "Store.ByRole",
              STORE + "Store.AllUsers", "user/server/server.go::roleFromProto", *CALLER)

    @staticmethod
    def reduce(a: Page, s: Desk, by: Actor | None) -> Show:
        role = a.role if a.role not in (None, "USER_ROLE_UNSPECIFIED") else None
        users = by_name(u for u in s.users if role is None or u.role == role)
        shown, token = paged(users, a.page_size, a.page_token)
        return Show(UserPage(tuple(view(u, True, False) for u in shown), token))


class ListAgents(Action[Team, Desk]):
    """The agents by name, of one team when a team is named. An admin is not an agent."""

    accept = Team
    rules = (rules.agents_only,)
    source = (SERVICE + "Service.Agents", SERVICE + "Service.requireStaff", SERVICE + "sortByName", STORE + "Store.ByRole", *CALLER)

    @staticmethod
    def reduce(a: Team, s: Desk, by: Actor | None) -> Show:
        agents = by_name(u for u in s.users if u.role == AGENT and (not a.team_id or u.team_id == a.team_id))
        return Show(AgentList(tuple(view(u, True, False) for u in agents)))


class SetRole(Action[Person, Desk]):
    """An admin gives a person a role. Their team stays as it was."""

    accept = Person
    rules = (rules.admins_only, rules.role_required, rules.no_such_user)
    source = (SERVICE + "Service.SetRole", SERVICE + "Service.requireAdmin", STORE + "Store.SaveUser", DOMAIN + "ValidRole",
              "user/server/server.go::roleFromProto", *CALLER)

    @staticmethod
    def reduce(a: Person, s: Desk, by: Actor | None) -> Transaction:
        changed = replace(s.users[a.sub], role=a.role)
        return Transaction(Update(s.users, a.sub, changed), says=(view(changed, True, False),))


class CreateTeam(Action[Team, Desk]):
    """An admin creates a team from a name, with a lead and members, and moves each of them into it."""

    accept = Team
    rules = (rules.admins_only, rules.team_name_required, rules.stray_in_new_team, rules.team_exists)
    source = (SERVICE + "Service.CreateTeam", SERVICE + "Service.checkMembers", SERVICE + "Service.syncMembers",
              SERVICE + "containsString", STORE + "Store.CreateTeam", STORE + "Store.SaveUser", DOMAIN + "NewTeam",
              DOMAIN + "TeamID", DOMAIN + "ValidTeamName", DOMAIN + "Unique", DOMAIN + "Add", *CALLER)

    @staticmethod
    def reduce(a: Team, s: Desk, by: Actor | None) -> Transaction:
        team_id = team_id_of(a.name)
        a.set(team_id=team_id)
        team = TeamRecord(team_id, (a.name or "").strip(), a.lead_id or "", rules.created_members(a))
        return Transaction(Create(s.teams, team), *sync_members(s, team, ()), says=(team_view(team),))


class UpdateTeam(Action[Team, Desk]):
    """An admin renames a team or names its lead. A new lead joins the team; the old lead stays a member."""

    accept = Team
    rules = (rules.admins_only, rules.no_such_team, rules.team_name_invalid, rules.stray_lead)
    source = (SERVICE + "Service.UpdateTeam", SERVICE + "Service.checkMembers", SERVICE + "Service.syncMembers",
              SERVICE + "containsString", STORE + "Store.Team", STORE + "Store.SaveTeam", STORE + "Store.SaveUser",
              DOMAIN + "ValidTeamName", DOMAIN + "Add", *CALLER)

    @staticmethod
    def reduce(a: Team, s: Desk, by: Actor | None) -> Transaction:
        current = s.teams[a.team_id]
        team = current
        if a.name:
            team = replace(team, name=a.name.strip())
        if a.lead_id:
            team = replace(team, lead_id=a.lead_id, member_ids=add(team.member_ids, a.lead_id))
        return Transaction(Update(s.teams, a.team_id, team), *sync_members(s, team, current.member_ids),
                           says=(team_view(team),))


class SetTeamMembers(Action[Team, Desk]):
    """An admin names a team's members. The lead always stays; a member left out leaves the team."""

    accept = Team
    rules = (rules.admins_only, rules.no_such_team, rules.stray_member)
    source = (SERVICE + "Service.SetTeamMembers", SERVICE + "Service.checkMembers", SERVICE + "Service.syncMembers",
              SERVICE + "containsString", STORE + "Store.Team", STORE + "Store.SaveTeam", STORE + "Store.SaveUser",
              DOMAIN + "Unique", DOMAIN + "Add", *CALLER)

    @staticmethod
    def reduce(a: Team, s: Desk, by: Actor | None) -> Transaction:
        current = s.teams[a.team_id]
        team = replace(current, member_ids=rules.set_members(a, s))
        return Transaction(Update(s.teams, a.team_id, team), *sync_members(s, team, current.member_ids),
                           says=(team_view(team),))


class ReadTeam(Action[Team, Desk]):
    """One team, for staff."""

    accept = Team
    rules = (rules.agents_only, rules.no_such_team)
    source = (SERVICE + "Service.Team", SERVICE + "Service.requireStaff", STORE + "Store.Team", *CALLER)

    @staticmethod
    def reduce(a: Team, s: Desk, by: Actor | None) -> Show:
        return Show(team_view(s.teams[a.team_id]))


class ListTeams(Action[object, Desk]):
    """Every team, by name, for staff."""

    rules = (rules.agents_only,)
    source = (SERVICE + "Service.ListTeams", SERVICE + "Service.requireStaff", STORE + "Store.Teams", *CALLER)

    @staticmethod
    def reduce(a: object, s: Desk, by: Actor | None) -> Show:
        return Show(TeamList(tuple(team_view(t) for t in sorted(s.teams, key=lambda t: t.name))))


class ReadPreferences(Action[Person, Desk]):
    """A person's effective notification choices: their own, or anyone's for a service of the desk."""

    accept = Person
    rules = (rules.service_names_nobody, rules.preferences_private, rules.no_such_recipient)
    source = (SERVICE + "Service.Preferences", DOMAIN + "User.EffectivePrefs", DOMAIN + "DefaultPrefs", DOMAIN + "Kinds",
              "user/server/server.go::prefsToProto", *CALLER)

    @staticmethod
    def reduce(a: Person, s: Desk, by: Actor | None) -> Show:
        assert by is not None
        sub = a.sub if rules.is_service(by) else by.handle
        return Show(preferences_view(s.users[sub]))


class SetPreferences(Action[Prefs, Desk]):
    """A person keeps their choice for each kind they send, and their language and time zone when they send one."""

    accept = Prefs
    rules = (rules.service_has_no_preferences, rules.unknown_kind)
    source = (SERVICE + "Service.SetPreferences", SERVICE + "PrefsInput", DOMAIN + "MergePrefs", DOMAIN + "Kinds",
              STORE + "Store.SaveUser", "user/server/server.go::prefsToProto", *CALLER)

    @staticmethod
    def reduce(a: Prefs, s: Desk, by: Actor | None) -> Transaction:
        assert by is not None
        user = s.users[by.handle]
        settings = a.preferences
        choices = tuple(KindPref(c.kind, c.push, c.sms) for c in ((settings.kinds or ()) if settings else ()))
        changed = replace(
            user,
            prefs=merge_prefs(user.prefs, choices),
            locale=(settings.locale if settings and settings.locale else user.locale),
            time_zone=(settings.time_zone if settings and settings.time_zone else user.time_zone),
        )
        return Transaction(Update(s.users, by.handle, changed), says=(preferences_view(changed),))

