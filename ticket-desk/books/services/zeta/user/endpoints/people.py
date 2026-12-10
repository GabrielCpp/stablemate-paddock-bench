"""The calls about people: who am I, who is that, every profile, the agents, and a role change."""

from ostler.book import STATUS, Answer, Bearer, Code, Rpc

from ..model import actions
from .shapes import AGENTS, FOR_ADMINS, FOR_AGENTS, GET_USER, LIST_AGENTS, LIST_USERS, NOT_SIGNED_IN, SET_ROLE, USER, USERS
from .wiring import SERVER, WIRING

PROFILE = (SERVER + "userToProto", SERVER + "roleToProto")


class GetMe(Rpc):
    rpc = "user.v1.UserService/GetMe"
    host = "user"
    auth = (Bearer(),)
    answers = (
        Answer(Code.OK, USER, "the caller's own profile, with their email and their phone"),
        Answer(Code.INVALID_ARGUMENT, STATUS, "the caller is a service of the desk, which has no profile"),
        NOT_SIGNED_IN,
    )
    source = (SERVER + "Server.GetMe", *PROFILE, *actions.ReadMe.source, *WIRING)
    does = "Reads the caller's own profile. The first call of a person makes their profile from what the identity provider says of them."
    carries = actions.ReadMe


class GetUser(Rpc):
    rpc = "user.v1.UserService/GetUser"
    host = "user"
    auth = (Bearer(),)
    body = GET_USER
    answers = (
        Answer(Code.OK, USER, "the profile, with the email and the phone the caller may see"),
        Answer(Code.INVALID_ARGUMENT, STATUS, "no sub was sent"),
        Answer(Code.NOT_FOUND, STATUS, "nobody goes by this sub, handle or email"),
        NOT_SIGNED_IN,
    )
    source = (SERVER + "Server.GetUser", *PROFILE, *actions.ReadUser.source, *WIRING)
    does = ("Reads one profile by sub, by the handle before the @ of an email in any case, or by an email in any case. "
            "Staff and the person see the email; only the person and a service see the phone.")
    carries = actions.ReadUser


class ListUsers(Rpc):
    rpc = "user.v1.UserService/ListUsers"
    host = "user"
    auth = (Bearer(),)
    body = LIST_USERS
    answers = (
        Answer(Code.OK, USERS, "a page of profiles by name, and the token of the next page"),
        FOR_ADMINS,
        Answer(Code.INVALID_ARGUMENT, STATUS, "the page token is not one the service gave"),
        NOT_SIGNED_IN,
    )
    source = (SERVER + "Server.ListUsers", SERVER + "usersToProto", *PROFILE, *actions.ListUsers.source,
              "internal/pagination/pagination.go", *WIRING)
    does = "Lists the profiles, of one role or all, sorted by name, 25 to a page unless the caller asks for up to 100."
    carries = actions.ListUsers


class ListAgents(Rpc):
    rpc = "user.v1.UserService/ListAgents"
    host = "user"
    auth = (Bearer(),)
    body = LIST_AGENTS
    answers = (Answer(Code.OK, AGENTS, "the agents by name"), FOR_AGENTS, NOT_SIGNED_IN)
    source = (SERVER + "Server.ListAgents", SERVER + "usersToProto", *PROFILE, *actions.ListAgents.source, *WIRING)
    does = "Lists the agents, of one team or all, by name. An admin is not listed. A team nobody made lists nobody."
    carries = actions.ListAgents


class SetRole(Rpc):
    rpc = "user.v1.UserService/SetRole"
    host = "user"
    auth = (Bearer(),)
    body = SET_ROLE
    answers = (
        Answer(Code.OK, USER, "the profile with its new role, its email and no phone"),
        FOR_ADMINS,
        Answer(Code.INVALID_ARGUMENT, STATUS, "no role was sent"),
        Answer(Code.NOT_FOUND, STATUS, "no profile has this exact sub"),
        NOT_SIGNED_IN,
    )
    source = (SERVER + "Server.SetRole", *PROFILE, *actions.SetRole.source, *WIRING)
    does = "Gives a person a role. The person keeps their team, and what they may do changes on their next call."
    carries = actions.SetRole


ALL = (GetMe, GetUser, ListUsers, ListAgents, SetRole)
