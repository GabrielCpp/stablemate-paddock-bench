from __future__ import annotations

from typing import Literal, assert_never

from ostler.servicebook import Action, Answer, Carries, Condition, Field, From, Gives, Listed, Opaque, Rpc, Writes
from services.third_party.company_sign_in.actors import colleague, customer
from services.zeta.shared.caller import BadToken, CheckCaller, NoToken, SignedIn
from services.zeta.ticket.answers import InvalidToken, MissingCredentials
from services.zeta.ticket.model.tickets import StoredTickets, Ticket


class Opened(Gives):
    pass


class NoTitle(Gives):
    pass


class KeepTicket(Action):
    """Keeps a new ticket for the person who asks."""

    type Outcome = Opened
    source = "ticket/store/store.go::Create"

    def result(self) -> tuple[Opened, Writes]:
        return Opened(), Writes(StoredTickets, "kept")


class OpenTicket(Action):
    """Opens a ticket for the person who asks."""

    type Outcome = Opened | NoTitle
    title: Literal["said", "left out"] = Condition(
        {"said": Ticket.title, "left out": Carries(title="")}, code="ticket/service/service.go::Create")
    kept: KeepTicket.Outcome = From(KeepTicket)
    source = "ticket/service/service.go::Create"

    def result(self) -> NoTitle | Opened:
        if self.title == "left out":
            return NoTitle()
        return self.kept


whole = {
    "id": Ticket.id, "title": Ticket.title, "description": Ticket.description,
    "category": Field(str), "priority": Field(str), "status": Field(str), "customerId": Field(str),
    "assigneeId": Field(str), "teamId": Field(str), "tags": Listed(Field(str)), "watcherIds": Listed(Field(str)),
    "assetIds": Listed(Field(str)), "articleIds": Listed(Field(str)), "attachmentIds": Listed(Field(str)),
    "sla": Opaque(dict, why="the clock moves it"), "createdAt": Opaque(why="the service reads its own clock"),
    "updatedAt": Ticket.updatedAt,
}


class TicketOpened(Answer, code="OK", shape=whole):
    pass


class TitleRequired(Answer, code="INVALID_ARGUMENT", shape="title is required"):
    pass


class CreateTicket(Rpc):
    """Opens a ticket and gives it back."""

    method = "ticket.v1.TicketService/CreateTicket"
    by = customer
    metadata = {"authorization": CheckCaller.token}
    takes = {"title": OpenTicket.title, "description": Ticket.description,
             "category": Field(str, one_of=("TICKET_CATEGORY_HARDWARE", "TICKET_CATEGORY_SOFTWARE",
                                            "TICKET_CATEGORY_ACCESS", "TICKET_CATEGORY_NETWORK", "TICKET_CATEGORY_OTHER"))}
    caller: CheckCaller.Outcome = From(CheckCaller)
    opened: OpenTicket.Outcome = From(OpenTicket)
    source = "ticket/server/server.go::CreateTicket"

    def result(self) -> TicketOpened | TitleRequired | MissingCredentials | InvalidToken:
        match self.caller:
            case NoToken():
                return MissingCredentials()
            case BadToken():
                return InvalidToken()
            case SignedIn():
                pass
            case _:
                assert_never(self.caller)
        match self.opened:
            case NoTitle():
                return TitleRequired()
            case Opened():
                return TicketOpened()
            case _:
                assert_never(self.opened)


class Mine(Gives):
    pass


class NothingMine(Gives):
    pass


class ReadMine(Action):
    """Reads the tickets of the person who asks, the open ones first."""

    type Outcome = Mine | NothingMine
    stored: StoredTickets.Value = From(StoredTickets, code="ticket/store/store.go::ByCustomer")
    source = "ticket/service/queries.go::ListMine"

    def result(self) -> Mine | NothingMine:
        return NothingMine() if self.stored == "absent" else Mine()


class MyTickets(Answer, code="OK"):
    tickets: list[dict]
    nextPageToken: str
    total: int


class ListMyTickets(Rpc):
    """Lists the tickets of the person who asks, the open ones first."""

    method = "ticket.v1.TicketService/ListMyTickets"
    by = (customer, colleague)
    metadata = {"authorization": CheckCaller.token}
    takes = {"page_size": Field(int, required=False)}
    caller: CheckCaller.Outcome = From(CheckCaller)
    read: ReadMine.Outcome = From(ReadMine)
    source = "ticket/server/server.go::ListMyTickets"

    def result(self) -> MyTickets | MissingCredentials | InvalidToken:
        match self.caller:
            case NoToken():
                return MissingCredentials()
            case BadToken():
                return InvalidToken()
            case SignedIn():
                pass
            case _:
                assert_never(self.caller)
        if isinstance(self.read, NothingMine):
            return MyTickets(tickets=[], nextPageToken="", total=0)
        return MyTickets(tickets=Listed(whole, StoredTickets), nextPageToken=Field(str), total=Field(int))
