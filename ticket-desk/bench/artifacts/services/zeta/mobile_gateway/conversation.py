from __future__ import annotations

from typing import assert_never

from ostler.servicebook import Answer, Endpoint, From
from services.third_party.company_sign_in.actors import customer
from services.zeta.mobile_gateway.answers import ForgedToken, NoCredentials, NotAllowed, NotFound, NotNow
from services.zeta.mobile_gateway.home import card
from services.zeta.mobile_gateway.tickets import remark
from services.zeta.shared.caller import BadToken, CheckCaller, NoToken, SignedIn
from services.zeta.ticket.finding import NoTicket, NotYours
from services.zeta.ticket.handling import Finished, NotReopened, NotTheCustomer, NoWords, Reopen, Reopened, Said, Say
from services.zeta.ticket.model.tickets import Ticket
from services.zeta.ticket.saving import ChangedMeanwhile


class ReplyKept(Answer, code=200, shape=remark):
    pass


class ReplyBlank(Answer, code=400, shape={"code": 3, "message": "comment text is required", "details": []}):
    pass


class SendReply(Endpoint):
    """Adds what a person says to their ticket, and gives it back the way the ticket page shows it."""

    route = "POST /v1/tickets/{ticket_id}/comments"
    by = customer
    headers = {"Authorization": CheckCaller.token}
    takes = {"ticket_id": Ticket.id, "body": Say.body}
    caller: CheckCaller.Outcome = From(CheckCaller)
    said: Say.Outcome = From(Say, code="mobile-gateway/service/service.go::AddComment")
    source = "mobile-gateway/service/service.go::AddComment"

    def result(self) -> ReplyKept | ReplyBlank | NotFound | NotAllowed | NotNow | NoCredentials | ForgedToken:
        match self.caller:
            case NoToken():
                return NoCredentials()
            case BadToken():
                return ForgedToken()
            case SignedIn():
                pass
            case _:
                assert_never(self.caller)
        match self.said:
            case NoTicket():
                return NotFound()
            case NotYours():
                return NotAllowed()
            case NoWords():
                return ReplyBlank()
            case Finished() | ChangedMeanwhile():
                return NotNow()
            case Said():
                return ReplyKept()
            case _:
                assert_never(self.said)


class OpenAgain(Answer, code=200, shape=card):
    pass


class OpenAgainTicket(Endpoint):
    """Opens a resolved ticket again, for the person whose problem came back."""

    route = "POST /v1/tickets/{ticket_id}:reopen"
    by = customer
    headers = {"Authorization": CheckCaller.token}
    takes = {"ticket_id": Ticket.id}
    caller: CheckCaller.Outcome = From(CheckCaller)
    reopened: Reopen.Outcome = From(Reopen, code="mobile-gateway/service/service.go::ReopenTicket")
    source = "mobile-gateway/service/service.go::ReopenTicket"

    def result(self) -> OpenAgain | NotFound | NotAllowed | NotNow | NoCredentials | ForgedToken:
        match self.caller:
            case NoToken():
                return NoCredentials()
            case BadToken():
                return ForgedToken()
            case SignedIn():
                pass
            case _:
                assert_never(self.caller)
        match self.reopened:
            case NotTheCustomer():
                return NotAllowed()
            case NoTicket():
                return NotFound()
            case NotYours():
                return NotAllowed()
            case NotReopened() | ChangedMeanwhile():
                return NotNow()
            case Reopened():
                return OpenAgain()
            case _:
                assert_never(self.reopened)
