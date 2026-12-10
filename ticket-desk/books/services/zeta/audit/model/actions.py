"""What the audit service does: it writes one entry for each event it hears, and lets an admin list and read them."""

from __future__ import annotations

import json
from typing import Any
from uuid import uuid4

from ostler.book import Action, Actor, Create, Show, Transaction

from ..fixtures.heard import AssetChange, Announced, NotificationSent, ReportReady, SlaAlert, TicketChange, Upload, UserChange
from ..fixtures.queries import EventKey, Query, Window
from . import rules
from .log import find, page
from .records import AuditEventRecord, AuditPage
from .state import AuditLog

DOMAIN = "audit/domain/event.go::"
SERVICE = "audit/service/service.go::"
STORE = "audit/store/store.go::"
INGEST = (SERVICE + "Service.Ingest", "audit/handlers/ingest.go::Ingest.Handle", "audit/handlers/ingest.go::Ingest.Run",
          "audit/handlers/ingest.go::NewIngest", "audit/app/container.go::Container.IngestRunner",
          "audit/app/container.go::NewContainer", "audit/app/commands.go::NewRootCmd",
          DOMAIN + "Translate", DOMAIN + "Event.Reindex", DOMAIN + "ObjectPK", DOMAIN + "TimeSK", DOMAIN + "Day",
          STORE + "Store.Put", STORE + "New")


def encode(value: Any) -> str:
    """JSON as Go writes a map: keys sorted, no spaces."""
    return json.dumps(value, separators=(",", ":"), sort_keys=True, ensure_ascii=False)


def sides(changes: tuple[tuple[str, str, str], ...]) -> tuple[str, str]:
    """Each changed field with the value it had, then with the value it took."""
    before = {f: was for f, was, _ in changes}
    after = {f: now for f, _, now in changes}
    return encode(before), encode(after)


def who(actor: str) -> str:
    """Spaces around a name are dropped, and an event that names nobody is written as by `unknown`. The service checks
    for nobody before it drops the spaces, so a name of spaces alone is kept empty: see DISAGREEMENTS.md, entry 2."""
    return actor.strip() or "unknown"


def subject(a: Announced) -> tuple[str, str]:
    """The object an entry is about, by its kind and its id: a notification is filed under the ticket or the asset it
    concerns, and under itself only when it concerns neither."""
    if isinstance(a, (TicketChange, SlaAlert)):
        return "ticket", a.ticket_id
    if isinstance(a, UserChange):
        return "user", a.sub
    if isinstance(a, AssetChange):
        return "asset", a.asset_id
    if isinstance(a, NotificationSent):
        if a.ticket_id:
            return "ticket", a.ticket_id
        if a.asset_id:
            return "asset", a.asset_id
        return "notification", a.notification_id
    if isinstance(a, ReportReady):
        return "report", a.report_id
    if isinstance(a, Upload):
        return "attachment", a.key
    raise TypeError(f"no audited object for {a!r}")


def entry(a: Announced, s: AuditLog, **fields: Any) -> Transaction:
    a.set(id=str(uuid4()))
    kind, ident = subject(a)
    values = {"before_json": "{}", "after_json": "{}", "request_id": "", "at": None, "object_kind": kind,
              "object_id": ident, **fields}
    values["actor"] = who(values["actor"])
    return Transaction(Create(s.events, AuditEventRecord(id=a.id or "", seq=s.placed(), **values)))


class RecordTicketChange(Action[TicketChange, AuditLog]):
    """A ticket was created, updated or commented on: the entry names the kind of change, the fields before and after,
    or for a comment who wrote it and whether it is internal."""

    accept = TicketChange
    source = INGEST + (DOMAIN + "sides", DOMAIN + "encode")

    @staticmethod
    def reduce(a: TicketChange, s: AuditLog, by: Actor | None) -> Transaction:
        before, after = sides(a.changes)
        if a.commented:
            after = encode({"comment_id": a.comment_id, "author": a.comment_author, "internal": a.comment_internal})
        return entry(a, s, actor=a.actor, action=f"ticket.{a.kind}",
                     before_json=before, after_json=after, request_id=a.request_id, origin="zeta.dynamostream",
                     at=a.occurred_at or None)


class RecordUserChange(Action[UserChange, AuditLog]):
    """A user's profile changed: the entry holds the fields before and after."""

    accept = UserChange
    source = INGEST + (DOMAIN + "sides", DOMAIN + "encode")

    @staticmethod
    def reduce(a: UserChange, s: AuditLog, by: Actor | None) -> Transaction:
        before, after = sides(a.changes)
        return entry(a, s, actor=a.actor, action="user.updated",
                     before_json=before, after_json=after, request_id=a.request_id, origin="zeta.dynamostream",
                     at=a.occurred_at or None)


class RecordAssetChange(Action[AssetChange, AuditLog]):
    """An asset changed: the entry holds the fields before and after."""

    accept = AssetChange
    source = INGEST + (DOMAIN + "sides", DOMAIN + "encode")

    @staticmethod
    def reduce(a: AssetChange, s: AuditLog, by: Actor | None) -> Transaction:
        before, after = sides(a.changes)
        return entry(a, s, actor=a.actor, action="asset.updated",
                     before_json=before, after_json=after, request_id=a.request_id, origin="zeta.dynamostream",
                     at=a.occurred_at or None)


class RecordSlaAlert(Action[SlaAlert, AuditLog]):
    """A ticket's timer is about to breach or has breached: the entry is by `svc:sla`, about the ticket, with the
    timer and its due time. The event carries no moment, so the entry is stamped when the bus took it."""

    accept = SlaAlert
    source = INGEST + (DOMAIN + "encode",)

    @staticmethod
    def reduce(a: SlaAlert, s: AuditLog, by: Actor | None) -> Transaction:
        return entry(a, s, actor="svc:sla", action=a.detail_type,
                     after_json=encode({"timer": a.timer, "due": a.due}), origin="zeta.sla")


class RecordNotificationSent(Action[NotificationSent, AuditLog]):
    """A notification went out: the entry is by `svc:notifications`, about the ticket or the asset it concerns, else
    about the notification itself, with its id, recipient, kind and channels."""

    accept = NotificationSent
    source = INGEST + (DOMAIN + "encode",)

    @staticmethod
    def reduce(a: NotificationSent, s: AuditLog, by: Actor | None) -> Transaction:
        after = encode({"notification_id": a.notification_id, "recipient": a.recipient, "kind": a.kind,
                        "channels": list(a.channels)})
        return entry(a, s, actor="svc:notifications", action="notification.sent", after_json=after,
                     origin="zeta.notifications")


class RecordReportReady(Action[ReportReady, AuditLog]):
    """A scheduled report is ready: the entry is by `svc:reporting`, about the report, with its kind and recipients."""

    accept = ReportReady
    source = INGEST + (DOMAIN + "encode",)

    @staticmethod
    def reduce(a: ReportReady, s: AuditLog, by: Actor | None) -> Transaction:
        return entry(a, s, actor="svc:reporting", action="report.ready",
                     after_json=encode({"kind": a.kind, "recipients": list(a.recipients)}), origin="zeta.reporting")


class RecordUpload(Action[Upload, AuditLog]):
    """A file landed in the attachments bucket: the entry is by `svc:attachment`, about the object key, with its size."""

    accept = Upload
    source = INGEST + (DOMAIN + "encode",)

    @staticmethod
    def reduce(a: Upload, s: AuditLog, by: Actor | None) -> Transaction:
        return entry(a, s, actor="svc:attachment", action="attachment.uploaded",
                     after_json=encode({"size": a.size}), origin="zeta.attachment")


LIST_SOURCE = (SERVICE + "Service.List", SERVICE + "Service.admin", SERVICE + "Service.Find", SERVICE + "sortEvents",
               "internal/pagination/pagination.go::Page", STORE + "Store.ByObject", STORE + "Store.ByActor",
               STORE + "Store.ByDay", STORE + "Store.Between", STORE + "rangeOf")


class ListEvents(Action[Query, AuditLog]):
    """An admin lists the events of an object, of an actor, or of a window, a page at a time."""

    accept = Query
    rules = rules.READ + (rules.page_token_known,)
    source = LIST_SOURCE

    @staticmethod
    def reduce(a: Query, s: AuditLog, by: Actor | None) -> Show:
        shown, token = page(find(s, a), a.page_size, a.page_token)
        return Show(AuditPage(tuple(shown), token))


class ReadEvent(Action[EventKey, AuditLog]):
    """An admin reads one event, named under the object it is about."""

    accept = EventKey
    rules = rules.READ + (rules.event_not_found,)
    source = (SERVICE + "Service.Get", SERVICE + "Service.admin", STORE + "Store.ByObject", STORE + "rangeOf")

    @staticmethod
    def reduce(a: EventKey, s: AuditLog, by: Actor | None) -> Show:
        return Show(next(e for e in s.events if e.id == a.event_id and e.object_kind == (a.object_kind or "")
                         and e.object_id == (a.object_id or "")))


class ExportEvents(Action[Window, AuditLog]):
    """An admin streams every event of a window, oldest first. The call streams its answer, so no run plays it."""

    accept = Window
    rules = rules.READ
    source = (SERVICE + "Service.Export", SERVICE + "Service.admin", SERVICE + "Service.Find", SERVICE + "sortEvents",
              STORE + "Store.Between", STORE + "Store.ByDay", STORE + "rangeOf")

    @staticmethod
    def reduce(a: Window, s: AuditLog, by: Actor | None) -> Show:
        return Show(tuple(find(s, Query(from_=a.from_, to=a.to))))
