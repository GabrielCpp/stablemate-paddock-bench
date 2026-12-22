from __future__ import annotations

from ostler.servicebook import Answer, Endpoint, Field, From, Listed, Opaque
from services.third_party.company_sign_in.actors import customer
from services.zeta.ticket.tickets import ListMyTickets, MyTickets

card = {
    "id": Field(str), "title": Field(str), "status": Field(str), "statusLabel": Field(str), "priority": Field(str),
    "category": Field(str), "slaDue": Opaque(object, why="a ticket may have no deadline"), "slaBreached": Field(bool),
    "updatedAt": Opaque(why="the service reads its own clock"),
}
article = {
    "id": Field(str), "title": Field(str), "category": Field(str), "helpful": Field(int),
    "updatedAt": Opaque(why="the service reads its own clock"),
}


class HomeOf(Answer, code=200):
    displayName: str
    openTickets: list[dict]
    unreadCount: int
    assetCount: int
    newestArticles: list[dict]


class GetHome(Endpoint):
    """Gives a person their open tickets, their counts and the newest articles."""

    route = "GET /v1/home"
    by = customer
    headers = {"Authorization": customer}
    tickets: str = From(ListMyTickets, collapse={"read": (MyTickets,)}, code="mobile-gateway/service/service.go::GetHome")
    source = "mobile-gateway/service/service.go::GetHome"

    def result(self) -> HomeOf:
        assert self.tickets
        return HomeOf(displayName=Field(str), openTickets=Listed(card, most=5), unreadCount=Field(int),
                      assetCount=Field(int), newestArticles=Listed(article, most=3))
