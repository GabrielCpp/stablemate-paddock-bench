from datetime import date

from ostler.book import Journey

from ..endpoints import GetPreferences, SetPreferences
from ..fixtures import Choice, myself, person, prefs, quiet, speaking
from ..model.cast import CASEY, DANA, SYSTEM


class CaseyTunesHerNotifications(Journey):
    """Casey reads how she is told about things: a push and a text for her tickets, a push for the
    rest. She stops comments from texting or pushing her, has mentions texted again, and reads her
    messages in French in Montreal. A kind the desk never sends is refused. Dana cannot read Casey's
    choices; the notifications service can, and is told it has none of its own."""

    def steps(self, today: date):
        yield GetPreferences(myself(), by=CASEY)
        yield SetPreferences(quiet("ticket.comment"), by=CASEY)
        yield SetPreferences(prefs(Choice("ticket.mention", False, True), Choice("report.ready", False, False)), by=CASEY)
        yield SetPreferences(speaking("fr", "America/Montreal"), by=CASEY)
        yield SetPreferences(quiet("ticket.deleted"), by=CASEY)
        yield GetPreferences(person("casey"), by=CASEY)
        yield GetPreferences(person("casey"), by=DANA)
        yield GetPreferences(person("casey"), by=SYSTEM)
        yield GetPreferences(myself(), by=SYSTEM)
        yield GetPreferences(person("nobody"), by=SYSTEM)
        yield SetPreferences(quiet("ticket.comment"), by=SYSTEM)
