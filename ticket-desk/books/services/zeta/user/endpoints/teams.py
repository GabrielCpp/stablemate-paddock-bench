"""The calls about teams: create one, rename it or name its lead, name its members, read one, read all."""

from ostler.book import STATUS, Answer, Bearer, Code, Rpc

from ..model import actions
from .shapes import CREATE_TEAM, FOR_ADMINS, FOR_AGENTS, GET_TEAM, NO_TEAM, NOT_SIGNED_IN, SET_TEAM_MEMBERS, TEAM, TEAMS, UPDATE_TEAM
from .wiring import SERVER, WIRING

TEAM_OUT = (SERVER + "teamToProto", SERVER + "teamResult")
NOT_AN_AGENT = "a member or the lead is not an agent or an admin, or names nobody"


class CreateTeam(Rpc):
    rpc = "user.v1.UserService/CreateTeam"
    host = "user"
    auth = (Bearer(),)
    body = CREATE_TEAM
    answers = (
        Answer(Code.OK, TEAM, "the team, its id made from its name, the lead among its members"),
        FOR_ADMINS,
        Answer(Code.INVALID_ARGUMENT, STATUS, "the name has fewer than two letters or digits or more than 80 characters, or " + NOT_AN_AGENT),
        Answer(Code.FAILED_PRECONDITION, STATUS, "a team already has the id this name makes"),
        NOT_SIGNED_IN,
    )
    source = (SERVER + "Server.CreateTeam", *TEAM_OUT, *actions.CreateTeam.source, *WIRING)
    does = "Creates a team and moves its lead and members into it, whatever team they were in before."
    carries = actions.CreateTeam


class UpdateTeam(Rpc):
    rpc = "user.v1.UserService/UpdateTeam"
    host = "user"
    auth = (Bearer(),)
    body = UPDATE_TEAM
    answers = (
        Answer(Code.OK, TEAM, "the team with its new name or lead; its id never changes"),
        FOR_ADMINS,
        NO_TEAM,
        Answer(Code.INVALID_ARGUMENT, STATUS, "the new name breaks the name's rules, or " + NOT_AN_AGENT),
        NOT_SIGNED_IN,
    )
    source = (SERVER + "Server.UpdateTeam", *TEAM_OUT, *actions.UpdateTeam.source, *WIRING)
    does = "Renames a team or names its lead. A new lead joins the members, and the old lead stays a member who no longer leads."
    carries = actions.UpdateTeam


class SetTeamMembers(Rpc):
    rpc = "user.v1.UserService/SetTeamMembers"
    host = "user"
    auth = (Bearer(),)
    body = SET_TEAM_MEMBERS
    answers = (
        Answer(Code.OK, TEAM, "the team with the members named and its lead"),
        FOR_ADMINS,
        NO_TEAM,
        Answer(Code.INVALID_ARGUMENT, STATUS, NOT_AN_AGENT),
        NOT_SIGNED_IN,
    )
    source = (SERVER + "Server.SetTeamMembers", *TEAM_OUT, *actions.SetTeamMembers.source, *WIRING)
    does = "Names a team's members. The lead stays whether named or not; a member left out leaves the team on their profile."
    carries = actions.SetTeamMembers


class GetTeam(Rpc):
    rpc = "user.v1.UserService/GetTeam"
    host = "user"
    auth = (Bearer(),)
    body = GET_TEAM
    answers = (Answer(Code.OK, TEAM, "the team"), FOR_AGENTS, NO_TEAM, NOT_SIGNED_IN)
    source = (SERVER + "Server.GetTeam", *TEAM_OUT, *actions.ReadTeam.source, *WIRING)
    does = "Reads one team, for staff."
    carries = actions.ReadTeam


class ListTeams(Rpc):
    rpc = "user.v1.UserService/ListTeams"
    host = "user"
    auth = (Bearer(),)
    answers = (Answer(Code.OK, TEAMS, "every team, by name"), FOR_AGENTS, NOT_SIGNED_IN)
    source = (SERVER + "Server.ListTeams", SERVER + "teamToProto", *actions.ListTeams.source, *WIRING)
    does = "Lists every team by name, for staff."
    carries = actions.ListTeams


ALL = (CreateTeam, UpdateTeam, SetTeamMembers, GetTeam, ListTeams)
