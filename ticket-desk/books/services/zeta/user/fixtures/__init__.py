"""What a caller hands the user service: a person to look up or promote, a page of profiles, a team,
and notification choices. The records the service keeps are in `model/`."""

from .people import Page, Person, as_role, myself, next_page, page, person
from .preferences import Choice, Prefs, Settings, prefs, quiet, speaking, texted
from .teams import Team, led_by, nowhere, staffed, team, unnamed

__all__ = [
    "Choice", "Page", "Person", "Prefs", "Settings", "Team", "as_role", "led_by", "myself", "next_page", "nowhere", "page", "person",
    "prefs", "quiet", "speaking", "staffed", "team", "texted", "unnamed",
]
