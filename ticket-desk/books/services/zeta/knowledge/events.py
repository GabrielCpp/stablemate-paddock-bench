"""The event the knowledge service hears. Its emitter has no book under this root, so the listener declares it."""

from ostler.book import Event, Field, Id, List, Object, Str

from .model.records import ArticleRecord, TicketRef

CHANGE = Object(
    "Change",
    field=Field(Str(), does="the ticket field that changed; article_ids is the one the service reads"),
    to=Field(Str(), does="the new value, ids joined by commas"),
    **{"from": Field(Id(ArticleRecord, Str()), does="the ids the ticket cited before, joined by commas; the book's events cite one article before at most")},
)


class TicketChanged(Event):
    """A ticket's stored record changed: it was opened, or one of its fields moved."""

    name = "ticket.changed"
    source = "zeta.dynamostream"
    owner = "the ticket table's stream, read by dynamostream and put on the ticket-desk bus"
    detail = Object(
        "TicketChanged",
        ticket_id=Field(Id(TicketRef, Str(), strangers="the ticket service issues ticket ids; the book types the ids its events carry")),
        actor=Field(Str()),
        kind=Field(Str(), does="created for a new ticket, updated for a change"),
        changes=Field(List(CHANGE)),
        snapshot=Field(Object("TicketSnapshot", article_ids=Field(List(Id(ArticleRecord, Str())), does="the articles the ticket cites now"))),
    )


EVENTS = (TicketChanged,)
