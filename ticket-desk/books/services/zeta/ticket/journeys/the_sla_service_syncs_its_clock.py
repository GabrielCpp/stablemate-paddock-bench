from datetime import date

from ostler.book import Journey

from ..endpoints import CreateTicket, GetTicket, SyncSla
from ..fixtures import sync, target, ticket
from ..model.cast import ALEX, CASEY, SERVICE


class TheSlaServiceSyncsItsClock(Journey):
    """The SLA service computes when Casey's ticket is due and writes the clock onto it, then pauses it while the desk
    waits. It writes nothing else and leaves the ticket's last change alone. A person cannot write the clock, and the
    clock cannot be written onto a ticket that does not exist."""

    def steps(self, today: date):
        printer = ticket("Printer jams on every page")
        yield CreateTicket(printer, by=CASEY)
        yield SyncSla(sync(printer, response_due="2030-01-02T09:00:00Z", resolution_due="2030-01-04T09:00:00Z"), by=SERVICE)
        yield SyncSla(sync(printer, response_due="2030-01-02T09:00:00Z", resolution_due="2030-01-04T09:00:00Z",
                           response_breached=True, paused=True), by=SERVICE)
        yield SyncSla(sync(printer, paused=True), by=ALEX)
        yield SyncSla(sync("TD-0", paused=True), by=SERVICE)
        yield GetTicket(target(printer), by=CASEY)
