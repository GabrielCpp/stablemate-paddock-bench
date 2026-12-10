"""What the play says about a ticket. One `Ticket` stands for one ticket through its whole story: the ticket service
opens it, hands it to a team, moves it, and the SLA service is asked for its clock by its id. The fields the ticket
service announces (category, priority, status, team) follow the ticket as it moves."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Iterable

from ostler.book import Actor, Fixture

from ..model.records import IN_PROGRESS, OPEN, PENDING, RESOLUTION, RESPONSE, RESOLVED


@dataclass(eq=False)
class Ticket(Fixture):
    ticket_id: str | None = None
    title: str | None = None
    category: str | None = None
    priority: str | None = None
    customer: str | None = None
    opened_by: str | None = None
    status: str | None = None
    team_id: str | None = None
    assignee_id: str | None = None
    to_status: str | None = None
    timer: str | None = None

    def __str__(self) -> str:
        return self.title or self.ticket_id or "(a ticket)"

    @classmethod
    def examples(cls, state: Any, by: Actor | None) -> Iterable[Ticket]:
        return (*(on(record) for record in state.tickets), opened("An example ticket"))


def opened(title: str, category: str = "hardware", priority: str = "normal", customer: str = "casey") -> Ticket:
    """A ticket the customer opens herself, as the ticket service starts every ticket: open, in no team."""
    return Ticket(title=title, category=category, priority=priority, customer=customer, opened_by=customer, status=OPEN,
                  team_id="")


def opened_for(title: str, customer: str, category: str = "access", priority: str = "high", by: str = "alex") -> Ticket:
    """A ticket an agent opens on a customer's behalf, say after a phone call."""
    return Ticket(title=title, category=category, priority=priority, customer=customer, opened_by=by, status=OPEN,
                  team_id="")


def on(record: Any) -> Ticket:
    """The ticket a stored clock belongs to, as the model last heard of it."""
    return Ticket(ticket_id=record.ticket_id, category=record.category, priority=record.priority,
                  customer=record.customer, status=record.status, team_id=record.team_id)


def handed_to(ticket: Ticket, team: str, assignee: str = "alex") -> Ticket:
    return ticket.but(team_id=team, assignee_id=assignee)


def moved_to(ticket: Ticket, status: str) -> Ticket:
    return ticket.but(to_status=status)


def taken_on(ticket: Ticket) -> Ticket:
    return moved_to(ticket, IN_PROGRESS)


def asked(ticket: Ticket) -> Ticket:
    return moved_to(ticket, PENDING)


def solved(ticket: Ticket) -> Ticket:
    return moved_to(ticket, RESOLVED)


def raised_to(ticket: Ticket, priority: str) -> Ticket:
    return ticket.but(to_status=None, priority=priority)


def response_of(ticket: Ticket) -> Ticket:
    return ticket.but(timer=RESPONSE)


def resolution_of(ticket: Ticket) -> Ticket:
    return ticket.but(timer=RESOLUTION)
