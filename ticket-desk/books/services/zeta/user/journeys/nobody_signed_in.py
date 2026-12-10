from datetime import date

from ostler.book import Journey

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
from ..fixtures import Team, as_role, myself, nowhere, page, person, quiet, team
from ..model.records import AGENT


class NobodySignedIn(Journey):
    """A program that brings no credential asks for every call of the service and is turned away
    before anything is read or written."""

    def steps(self, today: date):
        yield GetMe(by=None)
        yield GetUser(person("casey"), by=None)
        yield ListUsers(page(10), by=None)
        yield ListAgents(Team(), by=None)
        yield SetRole(as_role("dana", AGENT), by=None)
        yield CreateTeam(team("stray"), by=None)
        yield UpdateTeam(nowhere(name="stray"), by=None)
        yield SetTeamMembers(nowhere(member_ids=("alex",)), by=None)
        yield GetTeam(nowhere(), by=None)
        yield ListTeams(by=None)
        yield GetPreferences(myself(), by=None)
        yield SetPreferences(quiet("ticket.comment"), by=None)
