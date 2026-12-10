from datetime import date

from ostler.book import Journey

from ..endpoints import CreateTeam, GetTeam, GetUser, ListAgents, ListTeams, SetTeamMembers, UpdateTeam
from ..fixtures import led_by, person, team
from ..model.cast import ADMIN, ALEX, BLAIR, CASEY, MORGAN


class AnAdminBuildsATeam(Journey):
    """Ada opens a night desk led by Alex, with Blair in it, and both leave their seeded teams. A
    customer cannot read it and an agent cannot rename it. Ada cannot put Casey in it or create it
    twice. Alex reads it, Blair lists its agents, and Morgan finds it among the teams. Ada renames it
    and makes Morgan its lead, so Alex stays a member who no longer leads. Ada then keeps only
    Morgan, and Alex and Blair are in no team at all."""

    def steps(self, today: date):
        desk = led_by("alex", name="night", member_ids=("blair",))
        yield CreateTeam(desk, by=ADMIN)
        yield GetUser(person("alex"), by=MORGAN)
        yield GetUser(person("blair"), by=MORGAN)
        yield GetTeam(desk, by=CASEY)
        yield UpdateTeam(desk.but(name="late", lead_id=None, member_ids=None), by=MORGAN)
        yield CreateTeam(team("night", member_ids=("casey",)), by=ADMIN)
        yield CreateTeam(team("night"), by=ADMIN)
        yield GetTeam(desk, by=ALEX)
        yield ListAgents(desk, by=BLAIR)
        yield ListTeams(by=MORGAN)
        yield UpdateTeam(desk.but(name="late", lead_id="morgan", member_ids=None), by=ADMIN)
        yield GetUser(person("alex"), by=ADMIN)
        yield SetTeamMembers(desk.but(name=None, lead_id=None, member_ids=("casey",)), by=ADMIN)
        yield SetTeamMembers(desk.but(name=None, lead_id=None, member_ids=()), by=ADMIN)
        yield GetUser(person("alex"), by=ADMIN)
        yield GetUser(person("blair"), by=ADMIN)
        yield GetUser(person("morgan"), by=ADMIN)
        yield GetTeam(desk, by=ALEX)
