"""The events the audit ingest hears, as their emitters publish them on the `ticket-desk` bus. No book under this root
holds their emitters yet, so this book declares each one with the service that emits it."""

from __future__ import annotations

from ostler.book import Bool, Event, Field, Int, List, Object, Str

CHANGE = Object("Change", field=Field(Str()), **{"from": Field(Str())}, to=Field(Str()))
COMMENT = Object("Comment", id=Field(Str()), author=Field(Str()), internal=Field(Bool()), body=Field(Str()))


def stored_change(key: str) -> Object:
    return Object(**{key: Field(Str())}, actor=Field(Str()), request_id=Field(Str(), required=False),
                  changes=Field(List(CHANGE)), snapshot=Field(Object()),
                  occurred_at=Field(Str(format="date-time"), required=False))


class TicketChanged(Event):
    """A ticket's stored record changed: created, updated or commented on, by whom and which fields."""

    name = "ticket.changed"
    source = "zeta.dynamostream"
    owner = "ticket"
    detail = Object(ticket_id=Field(Str()), actor=Field(Str()), request_id=Field(Str(), required=False),
                    kind=Field(Str()), changes=Field(List(CHANGE)), comment_id=Field(Str(), required=False),
                    comment=Field(COMMENT, required=False), snapshot=Field(Object()),
                    occurred_at=Field(Str(format="date-time"), required=False))


class UserChanged(Event):
    """A user's stored profile changed."""

    name = "user.changed"
    source = "zeta.dynamostream"
    owner = "user"
    detail = stored_change("sub")


class AssetChanged(Event):
    """An asset's stored record changed."""

    name = "asset.changed"
    source = "zeta.dynamostream"
    owner = "asset"
    detail = stored_change("asset_id")


SLA_DETAIL = Object(ticket_id=Field(Str()), timer=Field(Str()), due=Field(Str(format="date-time")), team=Field(Str()),
                    assignee=Field(Str(), required=False), title=Field(Str(), required=False))


class SlaBreachWarning(Event):
    """A ticket's timer is close to its due time."""

    name = "sla.breach_warning"
    source = "zeta.sla"
    owner = "sla"
    detail = SLA_DETAIL


class SlaBreached(Event):
    """A ticket's timer went past its due time."""

    name = "sla.breached"
    source = "zeta.sla"
    owner = "sla"
    detail = SLA_DETAIL


class NotificationSentEvent(Event):
    """A notification was delivered to a person on one or more channels."""

    name = "notification.sent"
    source = "zeta.notifications"
    owner = "notifications"
    detail = Object(notification_id=Field(Str()), recipient=Field(Str()), kind=Field(Str()),
                    channels=Field(List(Str())), ticket_id=Field(Str(), required=False),
                    asset_id=Field(Str(), required=False))


class ReportReadyEvent(Event):
    """A scheduled report was built and is ready for its recipients."""

    name = "report.ready"
    source = "zeta.reporting"
    owner = "reporting"
    detail = Object(report_id=Field(Str()), kind=Field(Str()), recipients=Field(List(Str())))


class ObjectCreated(Event):
    """A file landed in the attachments bucket."""

    name = "Object Created"
    source = "zeta.attachment"
    owner = "attachment"
    detail = Object(bucket=Field(Object(name=Field(Str()))), object=Field(Object(key=Field(Str()), size=Field(Int()))))


ALL = (TicketChanged, UserChanged, AssetChanged, SlaBreachWarning, SlaBreached, NotificationSentEvent,
       ReportReadyEvent, ObjectCreated)
