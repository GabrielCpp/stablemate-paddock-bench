from .people import ALL as PEOPLE
from .people import GetMe, GetUser, ListAgents, ListUsers, SetRole
from .preferences import ALL as PREFERENCES
from .preferences import GetPreferences, SetPreferences
from .teams import ALL as TEAMS
from .teams import CreateTeam, GetTeam, ListTeams, SetTeamMembers, UpdateTeam

ALL = (*PEOPLE, *TEAMS, *PREFERENCES)

__all__ = [
    "ALL", "CreateTeam", "GetMe", "GetPreferences", "GetTeam", "GetUser", "ListAgents", "ListTeams", "ListUsers",
    "SetPreferences", "SetRole", "SetTeamMembers", "UpdateTeam",
]
