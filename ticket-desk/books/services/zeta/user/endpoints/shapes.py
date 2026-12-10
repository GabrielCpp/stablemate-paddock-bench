"""Every message the user service answers or takes, declared once, under the names the proto file
gives them. A person is named by their sub, which the identity provider issued. A team is named by
an id the service makes from the team's name, so a cell's team takes a name the run makes unique and
the id follows from it."""

from ostler.book import STATUS, Answer, Bool, Code, Enum, Field, Id, Int, List, Object, Str, Token

from ..model.records import ROLES, TEAM_NAME_MAX, TeamRecord, UserRecord

USER_ID = Id(UserRecord, Str(), strangers="a sub is the subject the identity provider issued; the user service never makes one")
TEAM_ID = Id(TeamRecord, Str(), minted="a team's id is its name in lower case, and teams live as long as the environment, so a cell's team needs a name no earlier team took")
TEAM_NAME = Id(TeamRecord, Str(max_len=TEAM_NAME_MAX), minted="the team's id is made from this name, so the name carries the same unique word")
ROLE = Enum(ROLES)
STAMP = "stamped by the service's clock the first time the person called it"

USER = Object(
    "User",
    sub=Field(USER_ID, does="who the profile belongs to"),
    email=Field(Str(), does="empty unless the caller is staff, a service or the person"),
    name=Field(Str(), does="the name the person signed in with, or the handle of their email in capitals"),
    phone=Field(Str(), does="empty unless the caller is the person or a service"),
    role=Field(ROLE, does="customer, agent or admin"),
    team_id=Field(TEAM_ID, does="the team the person works in, empty for none"),
    is_team_lead=Field(Bool(), does="whether the person leads that team"),
    created_at=Field(Str(format="date-time"), opaque=STAMP),
)

GET_USER = Object("GetUserRequest", sub=Field(USER_ID, does="a sub, the handle before the @ of an email, or an email"))
LIST_USERS = Object(
    "ListUsersRequest",
    role=Field(ROLE, required=False, does="only the profiles of this role; left out, every profile"),
    page_size=Field(Int(), required=False, does="25 when left out or not above 0, at most 100"),
    page_token=Field(Token("users"), required=False, does="the next_page_token of the page before"),
)
USERS = Object(
    "ListUsersResponse",
    users=Field(List(USER), does="the profiles by name, each with its email and no phone"),
    next_page_token=Field(Token("users"), does="empty on the last page"),
)
LIST_AGENTS = Object("ListAgentsRequest", team_id=Field(TEAM_ID, required=False, does="only the agents of this team; left out, every agent"))
AGENTS = Object("ListAgentsResponse", agents=Field(List(USER), does="the agents by name, each with its email and no phone"))
SET_ROLE = Object("SetRoleRequest", sub=Field(USER_ID, does="the exact sub of the person"), role=Field(ROLE, does="the role they get"))

TEAM = Object(
    "Team",
    id=Field(TEAM_ID, does="the team's name in lower case"),
    name=Field(TEAM_NAME, does="the name as the admin gave it, trimmed"),
    lead_id=Field(USER_ID, does="the sub of the lead, empty for none"),
    member_ids=Field(List(USER_ID), does="the members in the order they were named, the lead among them"),
)
CREATE_TEAM = Object(
    "CreateTeamRequest",
    name=Field(TEAM_NAME, does="two letters or digits at least, 80 characters at most"),
    lead_id=Field(USER_ID, required=False, does="the sub of the lead, who joins the members; left out, no lead"),
    member_ids=Field(List(USER_ID), required=False, does="agents or admins; left out, none"),
)
UPDATE_TEAM = Object(
    "UpdateTeamRequest",
    team_id=Field(TEAM_ID, does="the team"),
    name=Field(TEAM_NAME, required=False, does="the new name; left out, the name stays"),
    lead_id=Field(USER_ID, required=False, does="the sub of the new lead, who joins the members; left out, the lead stays"),
)
GET_TEAM = Object("GetTeamRequest", team_id=Field(TEAM_ID, does="the team"))
TEAMS = Object("ListTeamsResponse", teams=Field(List(TEAM), does="every team, by name"))
SET_TEAM_MEMBERS = Object(
    "SetTeamMembersRequest",
    team_id=Field(TEAM_ID, does="the team"),
    member_ids=Field(List(USER_ID), required=False, does="the members it keeps, besides its lead"),
)

KIND_PREFERENCE = Object(
    "KindPreference",
    kind=Field(Str(), does="a notification kind of the desk"),
    push=Field(Bool(), does="send a push"),
    sms=Field(Bool(), does="send a text"),
    in_app=Field(Bool(), does="always true: the inbox always shows it"),
)
CHOICE = Object(
    "KindPreference",
    kind=Field(Str(), does="a notification kind of the desk"),
    push=Field(Bool(), required=False, does="send a push"),
    sms=Field(Bool(), required=False, does="send a text"),
)
PREFERENCES = Object(
    "Preferences",
    kinds=Field(List(KIND_PREFERENCE), does="every kind the desk sends, in the desk's order"),
    locale=Field(Str(), does="the language of messages, en unless chosen"),
    time_zone=Field(Str(), does="the time zone of messages, Europe/Paris unless chosen"),
)
SETTINGS = Object(
    "Preferences",
    kinds=Field(List(CHOICE), required=False, does="the kinds to change; a kind left out keeps its choice"),
    locale=Field(Str(), required=False, does="left out, the language stays"),
    time_zone=Field(Str(), required=False, does="left out, the time zone stays"),
)
GET_PREFERENCES = Object("GetPreferencesRequest", sub=Field(USER_ID, required=False, does="whose, by exact sub; left out, the caller's own"))
SET_PREFERENCES = Object("SetPreferencesRequest", preferences=Field(SETTINGS, required=False, does="what changes"))

NOT_SIGNED_IN = Answer(Code.UNAUTHENTICATED, STATUS, "the call carried no credential")
FOR_ADMINS = Answer(Code.PERMISSION_DENIED, STATUS, "the caller is neither an admin nor a service of the desk")
FOR_AGENTS = Answer(Code.PERMISSION_DENIED, STATUS, "the caller is a customer")
NO_TEAM = Answer(Code.NOT_FOUND, STATUS, "no team has this id")
