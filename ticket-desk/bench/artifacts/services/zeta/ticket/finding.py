from __future__ import annotations

from typing import Literal, assert_never

from ostler.servicebook import Action, Carries, Condition, From, Gives
from services.third_party.company_sign_in.actors import colleague, customer
from services.zeta.ticket.model.tickets import StoredTickets
from services.zeta.ticket.proving.fixtures import (
    a_closed_ticket,
    a_resolved_ticket,
    a_ticket_in_progress,
    a_waiting_ticket,
    an_open_ticket,
)

Standing = Literal["open", "in progress", "waiting for the customer", "resolved", "closed"]


class NoTicket(Gives):
    pass


class Found(Gives):
    standing: Standing


class NotYours(Gives):
    pass


class FindTicket(Action):
    """Looks a ticket up by its number, and says where it stands."""

    type Outcome = NoTicket | Found
    stored: StoredTickets.Value = From(StoredTickets, code="ticket/store/store.go::Get")
    named: Standing | Literal["no ticket"] = Condition(
        {"open": an_open_ticket, "in progress": a_ticket_in_progress, "waiting for the customer": a_waiting_ticket,
         "resolved": a_resolved_ticket, "closed": a_closed_ticket, "no ticket": Carries(ticket_id="TD-999999")},
        code="ticket/domain/transitions.go")
    source = "ticket/store/store.go::Get"

    def result(self) -> FindTicket.Outcome:
        if self.stored == StoredTickets.Value.ABSENT or self.named == "no ticket":
            return NoTicket()
        return Found(standing=self.named)


class OpenToReader(Action):
    """Shows a ticket to the person who opened it, to a watcher and to every agent, and to nobody else."""

    type Outcome = NoTicket | NotYours | Found
    ticket: FindTicket.Outcome = From(FindTicket)
    whose: Literal["theirs", "somebody else's"] = Condition(
        {"theirs": customer, "somebody else's": colleague}, code="ticket/domain/transitions.go::CanRead")
    source = "ticket/service/service.go::readable"

    def result(self) -> OpenToReader.Outcome:
        match self.ticket:
            case NoTicket():
                return self.ticket
            case Found():
                pass
            case _:
                assert_never(self.ticket)
        match self.whose:
            case "somebody else's":
                return NotYours()
            case "theirs":
                return self.ticket
            case _:
                assert_never(self.whose)
