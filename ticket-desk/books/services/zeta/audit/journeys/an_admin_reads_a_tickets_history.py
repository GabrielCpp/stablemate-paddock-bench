from datetime import date

from ostler.book import Journey

from ..endpoints.audit import GetAuditEvent, ListAuditEvents
from ..fixtures import (EventKey, moment, notified, of_object, sla_warning, ticket_moved, ticket_noted, ticket_opened,
                        unique)
from ..model.cast import ADMIN
from ..outside import NotificationSentHeard, SlaWarningHeard, TicketChangeHeard


class AnAdminReadsATicketsHistory(Journey):
    """Casey opens a ticket about a printer three days ago, Alex takes it on an hour later and leaves an internal note
    after another hour. The SLA clock warns that its resolution timer is close, and Casey is told by mail. Ada, the
    admin, reads the ticket's history oldest first, then only its updates, then only what happened between half past
    nine and ten that morning, and finally opens Alex's note on its own."""

    def steps(self, today: date):
        ticket = unique("ticket")
        opened = ticket_opened(ticket, "casey", moment(today, -3, 9), "Printer jams on every page")
        taken = ticket_moved(ticket, "alex", moment(today, -3, 10), "new", "in_progress", request_id=unique("request"))
        noted = ticket_noted(ticket, "alex", moment(today, -3, 11), "comment-1", internal=True)
        yield TicketChangeHeard(opened)
        yield TicketChangeHeard(taken)
        yield TicketChangeHeard(noted)
        yield SlaWarningHeard(sla_warning(ticket, moment(today, 1, 9)))
        yield NotificationSentHeard(notified("notification-1", "casey", "ticket_updated", ("email",), ticket=ticket))
        yield ListAuditEvents(of_object("ticket", ticket), by=ADMIN)
        yield ListAuditEvents(of_object("ticket", ticket, action="ticket.updated"), by=ADMIN)
        yield ListAuditEvents(of_object("ticket", ticket, from_=moment(today, -3, 9, 30), to=moment(today, -3, 10)),
                              by=ADMIN)
        yield GetAuditEvent(EventKey(object_kind="ticket", object_id=ticket, event_id=noted.id), by=ADMIN)
