"""The events on the `ticket-desk` bus this service hears and publishes. The ones other services publish are declared
here, by their listener, with `owner` naming the publisher, because no book of theirs sits under the root yet."""

from __future__ import annotations

from ostler.book import Bool, Event, Field, Id, List, Object, Str

from .model.records import ASSET, REPORT, TICKET, NotificationRecord

CHANGE = Object("FieldChange", field=Field(Str()), **{"from": Field(Str())}, to=Field(Str()))
COMMENT = Object("TicketComment", id=Field(Str()), author=Field(Str()), internal=Field(Bool()), body=Field(Str()),
                 mentions=Field(List(Str()), required=False))
TICKET_SNAPSHOT = Object("TicketSnapshot", title=Field(Str()), customer_id=Field(Str()), assignee_id=Field(Str()),
                         watcher_ids=Field(List(Str())))


class TicketChanged(Event):
    """A ticket's stored record changed: opened, commented on, or updated."""

    name = "ticket.changed"
    source = "zeta.dynamostream"
    owner = "dynamostream"
    detail = Object("TicketChangedDetail", ticket_id=Field(Id(TICKET.record, Str())), actor=Field(Str()),
                    kind=Field(Str()), changes=Field(List(CHANGE)), comment_id=Field(Str(), required=False),
                    comment=Field(COMMENT, required=False), snapshot=Field(TICKET_SNAPSHOT),
                    occurred_at=Field(Str(format="date-time"), required=False))


SLA = Object("SlaEventDetail", ticket_id=Field(Id(TICKET.record, Str())), timer=Field(Str()),
             due=Field(Str(format="date-time")), team=Field(Str()), assignee=Field(Str(), required=False),
             title=Field(Str(), required=False))


class SlaBreachWarning(Event):
    """A ticket's timer is close to its due time."""

    name = "sla.breach_warning"
    source = "zeta.sla"
    owner = "sla"
    detail = SLA


class SlaBreached(Event):
    """A ticket's timer went past its due time."""

    name = "sla.breached"
    source = "zeta.sla"
    owner = "sla"
    detail = SLA


class AssetChanged(Event):
    """An asset's stored record changed, such as the person who holds it."""

    name = "asset.changed"
    source = "zeta.dynamostream"
    owner = "dynamostream"
    detail = Object("AssetChangedDetail", asset_id=Field(Id(ASSET.record, Str())), actor=Field(Str()),
                    changes=Field(List(CHANGE)), snapshot=Field(Object("AssetSnapshot", name=Field(Str()))),
                    occurred_at=Field(Str(format="date-time"), required=False))


class ReportReady(Event):
    """A report finished building and the people it is for can open it."""

    name = "report.ready"
    source = "zeta.reporting"
    owner = "reporting"
    detail = Object("ReportReadyDetail", report_id=Field(Id(REPORT.record, Str())), kind=Field(Str()),
                    recipients=Field(List(Str())))


class NotificationRequested(Event):
    """A service asked for people to be notified; the dispatcher delivers it."""

    name = "notification.requested"
    source = "zeta.notifications"
    detail = Object("NotificationRequestedDetail", recipients=Field(List(Str())), kind=Field(Str()), title=Field(Str()),
                    body=Field(Str()), ticket_id=Field(Str(), required=False), asset_id=Field(Str(), required=False),
                    actor=Field(Str()))


class NotificationSent(Event):
    """One person's notification was stored, with the channels it went out on."""

    name = "notification.sent"
    source = "zeta.notifications"
    detail = Object("NotificationSentDetail", notification_id=Field(Id(NotificationRecord, Str(format="hex32"))),
                    recipient=Field(Str()), kind=Field(Str()), channels=Field(List(Str())),
                    ticket_id=Field(Str(), required=False), asset_id=Field(Str(), required=False))


EVENTS = (TicketChanged, SlaBreachWarning, SlaBreached, AssetChanged, ReportReady, NotificationRequested)
