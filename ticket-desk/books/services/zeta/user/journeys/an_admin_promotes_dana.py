from datetime import date

from ostler.book import Journey

from ..endpoints import ListAgents, ListTeams, ListUsers, SetRole
from ..fixtures import Team, as_role, next_page, page, person
from ..model.cast import ADMIN, ALEX, DANA, SYSTEM
from ..model.records import AGENT, CUSTOMER


class AnAdminPromotesDana(Journey):
    """Ada pages through every profile two at a time, by name, until the last page carries no token.
    Dana cannot list the teams. Ada makes Dana an agent; Alex cannot, and a role nobody names and a
    person nobody is are refused. Dana now reads the teams and is listed among the agents, with the
    agents' profiles. Ada makes her a customer again and she is turned away once more."""

    def steps(self, today: date):
        yield ListUsers(page(2), by=ADMIN)
        yield ListUsers(next_page(2, 2), by=ADMIN)
        yield ListUsers(next_page(2, 4), by=ADMIN)
        yield ListUsers(next_page(2, 6), by=ADMIN)
        yield ListTeams(by=DANA)
        yield SetRole(as_role("dana", AGENT), by=ALEX)
        yield SetRole(person("dana"), by=ADMIN)
        yield SetRole(as_role("nobody", AGENT), by=ADMIN)
        yield SetRole(as_role("dana", AGENT), by=ADMIN)
        yield ListTeams(by=DANA)
        yield ListAgents(Team(), by=DANA)
        yield ListUsers(page(10, role=AGENT), by=SYSTEM)
        yield SetRole(as_role("dana", CUSTOMER), by=ADMIN)
        yield ListAgents(Team(), by=DANA)
