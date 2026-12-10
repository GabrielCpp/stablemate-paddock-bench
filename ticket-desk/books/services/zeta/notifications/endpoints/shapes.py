"""Every message the service takes and gives, under the proto file's names."""

from __future__ import annotations

from typing import Any

from ostler.book import Answer, Bool, Code, Enum, Field, Id, Int, List, Object, STATUS, Str
from ostler.book.entries import has, no_repeat

from ..model.records import ASSET, TICKET, USER, BusEvent, NotificationRecord

STAMPED = "the dispatcher stamps the time the bus gave the event it heard, which no request sets"
HISTORY = ("a standing account keeps every notification earlier runs and other services left it, so whether a page "
           "follows the ones this run made, and how many are unread in all, depends on history no model holds")

NOTIFICATION_ID = Id(NotificationRecord, Str(format="hex32"))
PERSON = Id(USER.record, Str(), strangers="a person's subject, which the identity provider issues and the user service keeps")
TICKET_ID = Id(TICKET.record, Str(), strangers="a ticket of the ticket service, which this service only carries")
ASSET_ID = Id(ASSET.record, Str(), strangers="an asset of the asset service, which this service only carries")


def only_unread(entries: list[Any]) -> list[str]:
    """every entry is unread"""
    return [str(e.get("id", "")) for e in entries if isinstance(e, dict) and e.get("read")]


NOTIFICATION = Object(
    "Notification",
    id=Field(NOTIFICATION_ID, does="derived from the event the dispatcher heard and the recipient, so one event "
                                   "notifies a person once"),
    recipient_id=Field(PERSON, does="the person whose inbox holds it"),
    kind=Field(Str(), does="what happened: ticket.status, sla.breached, report.ready, or the kind a service sent"),
    title=Field(Str()),
    body=Field(Str()),
    ticket_id=Field(TICKET_ID, does="the ticket it is about, empty when none"),
    asset_id=Field(ASSET_ID, does="the asset it is about, empty when none"),
    channels=Field(List(Enum(("in_app", "push", "sms"))),
                   does="in_app always; push when the recipient's preferences allow it and they registered a phone; "
                        "sms when their preferences allow it and they have a phone number"),
    read=Field(Bool()),
    created_at=Field(Str(format="date-time"), opaque=STAMPED),
)

INBOX = Object(
    "ListNotificationsResponse",
    notifications=Field(List(NOTIFICATION, entries=(has("id"), no_repeat("id"))), does="newest first"),
    next_page_token=Field(Str(), opaque=HISTORY),
)

UNREAD_INBOX = Object(
    "ListUnreadResponse",
    notifications=Field(List(NOTIFICATION, entries=(has("id"), no_repeat("id"), only_unread)), does="newest first"),
    next_page_token=Field(Str(), opaque=HISTORY),
    unread_count=Field(Int(), opaque=HISTORY, does="every unread notification of the caller, on every page"),
)

MARKED = Object("MarkReadResponse", marked=Field(Int(), does="how many of the named notifications were the caller's "
                                                             "and still unread"))
MARKED_ALL = Object("MarkAllReadResponse", marked=Field(Int(), opaque=HISTORY))

DEVICE = Object(
    "Device",
    push_token=Field(Str()),
    platform=Field(Str()),
    app_version=Field(Str()),
    registered_at=Field(Str(format="date-time"), opaque="the service's clock at the registration"),
)

REQUESTED = Object("SendNotificationResponse",
                   event_id=Field(Id(BusEvent, Str(format="uuid"), strangers="the bus issues it"),
                                  opaque="the id the bus gave the notification.requested event"))

SEND = Object(
    "SendNotificationRequest",
    recipient_ids=Field(List(Str()), does="the subjects to notify; one the user service does not know gets nothing"),
    kind=Field(Str(classes={"a kind of the desk's own": "desk.pickup", "a known kind": "ticket.status"}),
               does="any text; a kind the user service has no preference for goes out in the app only"),
    title=Field(Str(classes={"a long title": "Your loan laptop is ready " * 20}), does="any text, stored as sent"),
    body=Field(Str(classes={"a long body": "Pick it up at the IT desk. " * 40}), required=False,
               does="left out, the notification has no body"),
    ticket_id=Field(TICKET_ID, required=False, does="left out, it is about no ticket"),
    asset_id=Field(ASSET_ID, required=False, does="left out, it is about no asset"),
    actor_id=Field(PERSON, required=False, does="read by nothing: the service takes the actor from the caller's token"),
)

PAGE = Object(
    "ListRequest",
    page_size=Field(Int(), required=False, does="25 when left out or not above 0, never more than 100"),
    page_token=Field(Str(classes={"not base64": "%%not-a-token%%", "an offset past the end": "bzo5OTk5"}),
                     required=False, does="the next_page_token of the page before; left out, the first page"),
)

PICK = Object("MarkReadRequest", ids=Field(List(NOTIFICATION_ID), required=False,
                                           does="the notifications to mark; one that is not the caller's is passed over"))

REGISTER = Object(
    "RegisterDeviceRequest",
    platform=Field(Str(classes={"windows": "windows"}), does="android or ios"),
    push_token=Field(Str(classes={"a long token": "book-phone-" + "f" * 150}),
                     does="the phone's token at the push provider"),
    app_version=Field(Str(classes={"a build suffix": "2.4.0-beta.3"}), required=False,
                      does="left out, the phone is kept with no version"),
)

FORGET = Object("UnregisterDeviceRequest",
                push_token=Field(Str(classes={"a token nobody registered": "book-phone-never-registered"}),
                                 does="the token of one of the caller's phones; any other token removes nothing"))

NOT_SIGNED_IN = Answer(Code.UNAUTHENTICATED, STATUS, "no bearer token, or one the identity provider did not sign")
NOT_A_PERSON = Answer(Code.PERMISSION_DENIED, STATUS, "the caller holds the service token, which names no person")
