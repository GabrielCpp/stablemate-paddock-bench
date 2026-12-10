"""The events of the `ticket-desk` bus the SLA service hears and publishes. It hears `ticket.changed`, which the
stream of the ticket service's table announces, and publishes a warning and a breach as its clock finds them. No book
under this root holds the ticket service, so this book declares the event it hears with the service that emits it."""

from __future__ import annotations

from ostler.book import Event, Field, List, Object, Str

CHANGE = Object("Change", field=Field(Str()), **{"from": Field(Str())}, to=Field(Str()))

SNAPSHOT = Object(
    "TicketSnapshot",
    status=Field(Str()), category=Field(Str()), priority=Field(Str()), customer_id=Field(Str()),
    team_id=Field(Str(), required=False), assignee_id=Field(Str(), required=False), title=Field(Str()),
    created_at=Field(Str(format="date-time")),
)


class TicketChanged(Event):
    """A ticket's stored record changed: created or updated, by whom, which fields moved, and the ticket as it now is."""

    name = "ticket.changed"
    source = "zeta.dynamostream"
    owner = "ticket"
    detail = Object(ticket_id=Field(Str()), actor=Field(Str()), kind=Field(Str()), changes=Field(List(CHANGE)),
                    snapshot=Field(SNAPSHOT), occurred_at=Field(Str(format="date-time")))


SLA_DETAIL = Object(ticket_id=Field(Str()), timer=Field(Str()), due=Field(Str(format="date-time")), team=Field(Str()),
                    assignee=Field(Str(), required=False), title=Field(Str(), required=False))


class SlaBreachWarning(Event):
    """A running timer of a ticket passed four fifths of its target."""

    name = "sla.breach_warning"
    source = "zeta.sla"
    detail = SLA_DETAIL


class SlaBreached(Event):
    """A running timer of a ticket went past its due time."""

    name = "sla.breached"
    source = "zeta.sla"
    detail = SLA_DETAIL


ALL = (TicketChanged, SlaBreachWarning, SlaBreached)
