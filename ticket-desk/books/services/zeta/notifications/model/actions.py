"""What each call and each heard event does to the state."""

from __future__ import annotations

from dataclasses import replace
from typing import Any
from uuid import uuid4

from ostler.book import Action, Actor, Code, Create, Defect, Delete, Show, Transaction, Update

from ..events import NotificationRequested, NotificationSent
from ..fixtures.devices import Phone
from ..fixtures.happenings import Handover, ReportDone, SlaTimer, TicketChange
from ..fixtures.inbox import Page, Pick
from ..fixtures.sending import Notify
from . import recipients as who
from . import rules
from .cast import LEADS, SERVICE
from .paging import page
from .records import APP, SHARED, DeviceRecord, Inbox, Marked, NotificationRecord, Requested, UnreadInbox, device_key
from .state import Notifications

DISPATCH = (
    APP + "handlers/dispatch.go::NewDispatch",
    APP + "handlers/dispatch.go::Dispatch.Handle",
    APP + "handlers/dispatch.go::Dispatch.resolve",
    APP + "handlers/dispatch.go::Dispatch.deliver",
    APP + "handlers/dispatch.go::Dispatch.sendPush",
    APP + "handlers/dispatch.go::smsText",
    APP + "handlers/providers.go::NewMessagingProvider",
    APP + "handlers/providers.go::MessagingProvider.Send",
    APP + "handlers/providers.go::NewPushProvider",
    APP + "handlers/providers.go::PushProvider.Send",
    APP + "handlers/providers.go::do",
    APP + "app/container.go::Container.DispatchRunner",
    APP + "app/directory.go::userDirectory.Person",
    APP + "app/directory.go::userDirectory.Preference",
    APP + "domain/recipients.go::ordered",
    APP + "domain/recipients.go::unique",
    SHARED + "userdir/userdir.go::Directory.User",
)


def mine(s: Notifications, by: Actor | None) -> list[NotificationRecord]:
    """The caller's notifications, newest first."""
    return list(reversed(s.notifications.where(recipient_id=getattr(by, "handle", ""))))


def deliver(s: Notifications, a: Any, targets: list[who.Target]) -> Transaction:
    rows = who.delivered(s, uuid4().hex, targets)
    a.set(notified={row.recipient_id: row.id for row in rows})
    return Transaction(*(Create(s.notifications, row) for row in rows))


class RequestNotification(Action[Notify, Notifications]):
    """A service asks for people to be notified. The call only publishes notification.requested and answers with the
    event's id; the dispatcher delivers it after the answer."""

    accept = Notify
    rules = (*rules.SIGNED_IN, rules.services_only, rules.send_needs_what_and_whom)
    emits = (NotificationRequested,)
    source = (APP + "service/service.go::Service.Send", SHARED + "bus/bus.go::EventBridge.Publish")

    @staticmethod
    def reduce(a: Notify, s: Notifications, by: Actor | None) -> Show:
        return Show(Requested(event_id=""))

    @staticmethod
    def announces(event: Any, a: Notify, s: Notifications, by: Actor | None) -> dict[str, Any]:
        """The recipients, kind, title and body as sent, and the caller's own subject as the actor."""
        return {"recipients": list(a.recipient_ids or ()), "kind": a.kind, "title": a.title, "body": a.body or "",
                "actor": getattr(by, "handle", "")}


LISTING_RULES = (*rules.A_PERSON, rules.bad_page_token)
LISTING = (APP + "service/service.go::Service.List", APP + "service/service.go::self",
           SHARED + "pagination/pagination.go::Page")


class ReadInbox(Action[Page, Notifications]):
    accept = Page
    rules = LISTING_RULES
    source = LISTING

    @staticmethod
    def reduce(a: Page, s: Notifications, by: Actor | None) -> Show:
        items, token = page(mine(s, by), a.page_size, a.page_token)
        return Show(Inbox(items, token))


class ReadUnread(Action[Page, Notifications]):
    accept = Page
    rules = LISTING_RULES
    source = LISTING

    @staticmethod
    def reduce(a: Page, s: Notifications, by: Actor | None) -> Show:
        unread = [n for n in mine(s, by) if not n.read]
        items, token = page(unread, a.page_size, a.page_token)
        return Show(UnreadInbox(items, token, len(unread)))


def _marked(s: Notifications, picked: list[NotificationRecord]) -> Transaction:
    return Transaction(*(Update(s.notifications, n.id, replace(n, read=True)) for n in picked),
                       says=(Marked(len(picked)),))


class MarkSomeRead(Action[Pick, Notifications]):
    accept = Pick
    rules = rules.A_PERSON
    source = (APP + "service/service.go::Service.MarkRead", APP + "service/service.go::Service.mark")

    @staticmethod
    def reduce(a: Pick, s: Notifications, by: Actor | None) -> Transaction:
        wanted = set(a.ids)
        return _marked(s, [n for n in mine(s, by) if not n.read and n.id in wanted])


class MarkEverythingRead(Action[object, Notifications]):
    rules = rules.A_PERSON
    source = (APP + "service/service.go::Service.MarkAllRead", APP + "service/service.go::Service.mark")

    @staticmethod
    def reduce(a: object, s: Notifications, by: Actor | None) -> Transaction:
        return _marked(s, [n for n in mine(s, by) if not n.read])


class RegisterPhone(Action[Phone, Notifications]):
    accept = Phone
    rules = (*rules.A_PERSON, rules.unknown_platform, rules.no_push_token)
    source = (APP + "service/service.go::Service.RegisterDevice",)

    @staticmethod
    def reduce(a: Phone, s: Notifications, by: Actor | None) -> Transaction:
        owner = getattr(by, "handle", "")
        key = device_key(owner, a.push_token or "")
        row = DeviceRecord(key, owner, a.push_token or "", a.platform or "", a.app_version or "", "")
        return Transaction(Update(s.devices, key, row) if key in s.devices else Create(s.devices, row))


class ForgetPhone(Action[Phone, Notifications]):
    accept = Phone
    rules = rules.A_PERSON
    source = (APP + "service/service.go::Service.UnregisterDevice",)

    @staticmethod
    def reduce(a: Phone, s: Notifications, by: Actor | None) -> Transaction:
        key = device_key(getattr(by, "handle", ""), a.push_token or "")
        return Transaction(Delete(s.devices, key)) if key in s.devices else Transaction()


class DeliverRequest(Action[Notify, Notifications]):
    """The dispatcher hears notification.requested and writes one notification per recipient, the requesting service
    left out."""

    accept = Notify
    emits = (NotificationSent,)
    source = (*DISPATCH, APP + "domain/recipients.go::RequestedTargets")

    @staticmethod
    def reduce(a: Notify, s: Notifications, by: Actor | None) -> Transaction:
        return deliver(s, a, who.requested_targets(a, SERVICE.handle))


class HearTicketChange(Action[TicketChange, Notifications]):
    """The dispatcher hears ticket.changed and notifies the ticket's parties and the people a comment mentions."""

    accept = TicketChange
    emits = (NotificationSent,)
    source = (*DISPATCH, APP + "domain/recipients.go::TicketTargets", APP + "handlers/dispatch.go::Dispatch.staffCheck")

    @staticmethod
    def reduce(a: TicketChange, s: Notifications, by: Actor | None) -> Transaction:
        return deliver(s, a, who.ticket_targets(a))


def _team_unknown(a: SlaTimer, s: Notifications, by: Actor | None) -> bool:
    return bool(a.team) and a.team not in LEADS


TEAM_UNKNOWN = ("the user service answers NOT_FOUND for a team it does not know, the dispatcher reads that gRPC status "
                "as a failure instead of as a missing lead, and drops the whole event, the assignee's notification "
                "with it")


class HearSla(Action[SlaTimer, Notifications]):
    """What the dispatcher does with either SLA event: the team's lead and the ticket's assignee hear it."""

    accept = SlaTimer
    emits = (NotificationSent,)
    source = (*DISPATCH, APP + "domain/recipients.go::SlaTargets", APP + "app/directory.go::userDirectory.TeamLead")
    defects = (Defect[SlaTimer, Notifications]("the event of an unknown team is dropped", _team_unknown, Code.OK,
                                               why=TEAM_UNKNOWN, does=lambda a, s, by: Transaction()),)


class HearBreachWarning(HearSla):
    """The dispatcher hears sla.breach_warning and warns the team's lead and the ticket's assignee."""

    @staticmethod
    def reduce(a: SlaTimer, s: Notifications, by: Actor | None) -> Transaction:
        return deliver(s, a, who.sla_targets(a, warning=True))


class HearBreach(HearSla):
    """The dispatcher hears sla.breached and tells the team's lead and the ticket's assignee."""

    @staticmethod
    def reduce(a: SlaTimer, s: Notifications, by: Actor | None) -> Transaction:
        return deliver(s, a, who.sla_targets(a, warning=False))


class HearHandover(Action[Handover, Notifications]):
    """The dispatcher hears asset.changed and tells the asset's new holder, unless they took it themselves."""

    accept = Handover
    emits = (NotificationSent,)
    source = (*DISPATCH, APP + "domain/recipients.go::AssetTargets")

    @staticmethod
    def reduce(a: Handover, s: Notifications, by: Actor | None) -> Transaction:
        return deliver(s, a, who.asset_targets(a))


class HearReportReady(Action[ReportDone, Notifications]):
    """The dispatcher hears report.ready and tells each person the report is for."""

    accept = ReportDone
    emits = (NotificationSent,)
    source = (*DISPATCH, APP + "domain/recipients.go::ReportTargets")

    @staticmethod
    def reduce(a: ReportDone, s: Notifications, by: Actor | None) -> Transaction:
        return deliver(s, a, who.report_targets(a))
