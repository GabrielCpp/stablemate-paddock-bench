from __future__ import annotations

from typing import assert_never

from ostler.servicebook import Answer, Endpoint, Field, From, Listed, Opaque
from services.third_party.company_sign_in.actors import colleague, customer
from services.zeta.mobile_gateway.answers import ForgedToken, NoCredentials, NotAllowed, NotFound
from services.zeta.mobile_gateway.files import attachment
from services.zeta.mobile_gateway.home import article, card
from services.zeta.shared.caller import BadToken, CheckCaller, NoToken, SignedIn
from services.zeta.ticket.finding import Found, NoTicket, NotYours, OpenToReader
from services.zeta.ticket.model.tickets import Ticket
from services.zeta.ticket.tickets import NoTitle, Opened, OpenTicket


class Tickets(Answer, code=200):
    tickets: list[dict]
    nextPageToken: str


class ListTickets(Endpoint):
    """Lists the tickets of a person as the phone shows them."""

    route = "GET /v1/tickets"
    by = (customer, colleague)
    headers = {"Authorization": CheckCaller.token}
    takes = {"page_size": Field(int, required=False), "page_token": Field(str, required=False)}
    caller: CheckCaller.Outcome = From(CheckCaller)
    source = "mobile-gateway/service/service.go::ListMyTickets"

    def result(self) -> Tickets | NoCredentials | ForgedToken:
        match self.caller:
            case NoToken():
                return NoCredentials()
            case BadToken():
                return ForgedToken()
            case SignedIn():
                pass
            case _:
                assert_never(self.caller)
        return Tickets(tickets=Listed(card), nextPageToken=Field(str))


class Suggested(Answer, code=200):
    articles: list[dict]


class SuggestArticles(Endpoint):
    """Finds the help articles close to what a person types."""

    route = "GET /v1/articles:suggest"
    by = customer
    headers = {"Authorization": CheckCaller.token}
    takes = {"title": Field(str), "category": Field(str, required=False)}
    caller: CheckCaller.Outcome = From(CheckCaller)
    source = "mobile-gateway/service/service.go::SuggestArticles"

    def result(self) -> Suggested | NoCredentials | ForgedToken:
        match self.caller:
            case NoToken():
                return NoCredentials()
            case BadToken():
                return ForgedToken()
            case SignedIn():
                pass
            case _:
                assert_never(self.caller)
        return Suggested(articles=Listed(article))


class TicketFiled(Answer, code=200):
    ticket: dict
    suggestions: list[dict]


class TitleMissing(Answer, code=400, shape={"code": 3, "message": "title is required", "details": []}):
    pass


class FileTicket(Endpoint):
    """Opens a ticket for a person, and suggests articles on it."""

    route = "POST /v1/tickets"
    by = customer
    headers = {"Authorization": CheckCaller.token}
    takes = {"title": OpenTicket.title, "description": Ticket.description, "category": Field(str), "priority": Field(str)}
    caller: CheckCaller.Outcome = From(CheckCaller)
    opened: OpenTicket.Outcome = From(OpenTicket, code="mobile-gateway/service/service.go::CreateTicket")
    source = "mobile-gateway/service/service.go::CreateTicket"

    def result(self) -> TicketFiled | TitleMissing | NoCredentials | ForgedToken:
        match self.caller:
            case NoToken():
                return NoCredentials()
            case BadToken():
                return ForgedToken()
            case SignedIn():
                pass
            case _:
                assert_never(self.caller)
        match self.opened:
            case NoTitle():
                return TitleMissing()
            case Opened():
                return TicketFiled(ticket=card, suggestions=Listed(article))
            case _:
                assert_never(self.opened)


remark = {
    "id": Opaque(why="the service makes it"), "authorName": Field(str), "body": Field(str), "mine": Field(bool),
    "attachments": Listed(attachment), "createdAt": Opaque(why="the service reads its own clock"),
}


class TicketShown(Answer, code=200):
    ticket: dict
    description: str
    assigneeName: str
    comments: list[dict]
    attachments: list[dict]
    sla: dict
    assets: list[dict]
    canComment: bool
    canReopen: bool


class ReadTicket(Endpoint):
    """Gives one ticket with its comments, its devices and its deadlines."""

    route = "GET /v1/tickets/{ticket_id}"
    by = customer
    headers = {"Authorization": CheckCaller.token}
    takes = {"ticket_id": Ticket.id}
    caller: CheckCaller.Outcome = From(CheckCaller)
    found: OpenToReader.Outcome = From(OpenToReader, code="ticket/service/service.go::Get")
    source = "mobile-gateway/service/service.go::GetTicketDetail"

    def result(self) -> TicketShown | NotFound | NotAllowed | NoCredentials | ForgedToken:
        match self.caller:
            case NoToken():
                return NoCredentials()
            case BadToken():
                return ForgedToken()
            case SignedIn():
                pass
            case _:
                assert_never(self.caller)
        match self.found:
            case NoTicket():
                return NotFound()
            case NotYours():
                return NotAllowed()
            case Found():
                return TicketShown(
                    ticket=card, description=Field(str), assigneeName=Field(str), comments=Listed(remark),
                    attachments=Listed(attachment), sla=Opaque(dict, why="the clock moves it"),
                    assets=Listed(Opaque(dict)), canComment=Field(bool), canReopen=Field(bool))
            case _:
                assert_never(self.found)
