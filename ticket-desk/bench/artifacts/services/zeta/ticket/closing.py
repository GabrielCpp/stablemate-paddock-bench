from typing import assert_never

from ostler.servicebook import Action, From, Gives, Nothing, Tick, Unseen, Writes
from services.zeta.ticket.model.tickets import StoredTickets


class ResolvedClosed(Gives):
    pass


class CloseLongResolved(Action):
    """Closes each ticket that stayed resolved for the whole time its owner has to reopen it."""

    type Outcome = ResolvedClosed
    source = "ticket/service/service.go::AutoClose"

    def result(self) -> tuple[ResolvedClosed, Writes]:
        return ResolvedClosed(), Writes(StoredTickets, StoredTickets.Value.KEPT)


class CloseResolved(Tick):
    """Looks every minute for tickets that stayed resolved for three days."""

    every = "1 minute"
    closed: CloseLongResolved.Outcome = From(CloseLongResolved)
    source = "ticket/handlers/autoclose.go::AutoClose.Run"

    def result(self) -> Nothing:
        match self.closed:
            case ResolvedClosed():
                return Nothing("the closing itself is what the action writes")
            case _:
                assert_never(self.closed)


unseen = Unseen(CloseResolved.case(closed="ResolvedClosed"), "a resolved ticket closes three days later, longer than a play lasts", kind="clock")
