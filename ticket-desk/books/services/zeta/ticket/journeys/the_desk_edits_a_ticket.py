from datetime import date

from ostler.book import Journey

from ..endpoints import CreateTicket, GetTicket, ListTickets, UpdateTicket
from ..fixtures import Mask, Query, edit, tagged, target
from ..model.cast import ALEX, CASEY, MORGAN
from ..model.records import ACCESS, CATEGORY_UNSPECIFIED, HIGH, PRIORITY_UNSPECIFIED


class TheDeskEditsATicket(Journey):
    """Casey asks for the finance share in a ticket filed as hardware. Alex corrects its title, then its category and
    priority, and files it under another tag. An edit with no mask writes the fields sent non-empty. The desk cannot
    write a status through an edit, blank a title, drop the category or the priority, or send a mask naming nothing,
    and Casey cannot edit her own ticket."""

    def steps(self, today: date):
        share = tagged("share", title="Need the finance share", description="For quarter close.")
        yield CreateTicket(share, by=CASEY)
        yield UpdateTicket(edit(share, "title", title="Access to the finance share"), by=ALEX)
        yield UpdateTicket(edit(share, "category", "priority", category=ACCESS, priority=HIGH), by=ALEX)
        yield ListTickets(Query(tag="share", category=ACCESS, priority=HIGH), by=MORGAN)
        yield UpdateTicket(edit(share, description="Read access is enough."), by=MORGAN)
        yield UpdateTicket(edit(share, "tags", tags=("finance",)), by=ALEX)
        yield ListTickets(Query(tag="finance"), by=MORGAN)
        yield ListTickets(Query(tag="share"), by=MORGAN)
        yield UpdateTicket(edit(share, "status", title="Closed now"), by=ALEX)
        yield UpdateTicket(edit(share, "title", title="   "), by=ALEX)
        yield UpdateTicket(edit(share, "category", category=CATEGORY_UNSPECIFIED), by=ALEX)
        yield UpdateTicket(edit(share, "priority", priority=PRIORITY_UNSPECIFIED), by=ALEX)
        yield UpdateTicket(edit(share, "description", description="d" * 8001), by=ALEX)
        yield UpdateTicket(edit(share, title="Anything").but(update_mask=Mask()), by=ALEX)
        yield UpdateTicket(edit(share, "title", title="Mine now"), by=CASEY)
        yield GetTicket(target(share), by=CASEY)
