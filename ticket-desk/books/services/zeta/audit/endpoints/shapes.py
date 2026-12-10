"""Each message of the audit service, declared once, under the proto's field names."""

from __future__ import annotations

from ostler.book import STATUS, Answer, Code, Field, Id, Int, List, Object, Str, Token

from ..model.records import AuditEventRecord, AuditedObject, Request

NAMED_ELSEWHERE = "another service names the object; the audit service only files events under the name it was given"
REQUESTED = "the service that served the request names it; the audit service only copies it from the event"
OBJECT_ID = Id(AuditedObject, Str(), strangers=NAMED_ELSEWHERE)
KINDS = {"a kind no event of the base has": "attachment"}
ACTORS = {"a service": "svc:sla"}
ACTIONS = {"another action": "ticket.commented"}

STAMPED = ("the bus stamps an event that carries no moment of its own when it takes it, and the book cannot set "
           "that clock; an event that carries one keeps it, which the order and the window filters of a list show")

EVENT = Object(
    "AuditEvent",
    id=Field(Id(AuditEventRecord), does="the id of the bus event the entry was written from"),
    actor=Field(Str(), does="who did it: a user's sub, `svc:<service>` for a service, `unknown` when the event named nobody"),
    action=Field(Str(), does="what happened, such as `ticket.updated`, `user.updated` or `sla.breached`"),
    object_kind=Field(Str(), does="ticket, user, asset, notification, report or attachment"),
    object_id=Field(OBJECT_ID, does="the id of the object, as the service that owns it names it"),
    before_json=Field(Str(), does="the changed fields with the values they had, as a JSON object"),
    after_json=Field(Str(), does="the changed fields with the values they took, or what the event carried, as JSON"),
    request_id=Field(Id(Request, Str(), strangers=REQUESTED), does="the request that made the change, empty when the event carried none"),
    source=Field(Str(), reads="origin", does="the bus source the event came from"),
    at=Field(Str(format="date-time"), opaque=STAMPED, does="when it happened"),
)

PAGE = Object(
    "ListAuditEventsResponse",
    events=Field(List(EVENT), does="the events asked for, oldest first"),
    next_page_token=Field(Token("audit-events"), does="the token of the next page, empty on the last one"),
)

LIST_REQUEST = Object(
    "ListAuditEventsRequest",
    object_kind=Field(Str(classes=KINDS), required=False, does="with object_id, reads that object's events at any age"),
    object_id=Field(OBJECT_ID, required=False, does="without object_kind, keeps that object's events of the window only"),
    actor=Field(Str(classes=ACTORS), required=False, does="without an object, reads that actor's events at any age"),
    action=Field(Str(classes=ACTIONS), required=False, does="keeps the events of that action"),
    **{"from": Field(Str(format="date-time"), required=False, does="the window's first moment, inclusive")},
    to=Field(Str(format="date-time"), required=False, does="the window's last moment, inclusive; now when left out"),
    page_size=Field(Int(), required=False, does="25 when left out or not above zero, at most 100"),
    page_token=Field(Token("audit-events"), required=False, does="the next_page_token of the page before"),
)

GET_REQUEST = Object(
    "GetAuditEventRequest",
    object_kind=Field(Str(classes=KINDS), does="the kind of the object the event is about"),
    object_id=Field(OBJECT_ID, does="the id of the object the event is about"),
    event_id=Field(Id(AuditEventRecord), does="the event's id"),
)

EXPORT_REQUEST = Object(
    "ExportAuditEventsRequest",
    **{"from": Field(Str(format="date-time"), required=False, does="the window's first moment; seven days before `to` when left out")},
    to=Field(Str(format="date-time"), required=False, does="the window's last moment; now when left out"),
)

NOT_SIGNED_IN = Answer(Code.UNAUTHENTICATED, STATUS, "the call carries no bearer token, or one the identity provider did not sign")
NOT_AN_ADMIN = Answer(Code.PERMISSION_DENIED, STATUS, "the caller is a customer or an agent")
NO_DIRECTORY = Answer(Code.UNAVAILABLE, STATUS, "the user service, which says who the caller is, does not answer")
