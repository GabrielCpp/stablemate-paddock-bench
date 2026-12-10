"""The standing accounts a step names with `by=`. The identity provider of the stack knows six people and no other, so
every actor is a standing account: two customers and an agent are enough to tell every rule apart. Staff are agents,
admins and the service token; the service treats them alike."""

from __future__ import annotations

from dataclasses import dataclass, field

from ostler.book import Actor


@dataclass(frozen=True)
class Account(Actor):
    staff: bool = field(default=False, kw_only=True)


CASEY = Account("casey")
DANA = Account("dana")
ALEX = Account("alex", staff=True)

CAST = (CASEY, DANA, ALEX)

TICKET_READERS = {"TD-1": CASEY.handle, "TD-2": DANA.handle}
"""The seeded tickets the book attaches to, and the customer who opened each. The ticket service lets a customer read
the tickets they opened; `internal/seeddata/seeddata.go::Tickets` makes TD-1 Casey's laptop that will not boot and TD-2
Dana's request for the finance share."""

CASEYS_TICKET = "TD-1"
DANAS_TICKET = "TD-2"


def is_staff(by: Actor | None) -> bool:
    return isinstance(by, Account) and by.staff


def reads_ticket(by: Actor | None, ticket_id: str) -> bool:
    """Whether the ticket service lets this caller read the ticket. Staff skip the question altogether."""
    return by is not None and TICKET_READERS.get(ticket_id) == by.handle
