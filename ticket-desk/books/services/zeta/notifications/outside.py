"""What happens at other services that the dispatcher hears. Every notification a person reads arrives this way: no
call of the service writes one. The surface publishes each event on the bus as its publisher would, or, for a service's
request, sends SendNotification as that service, and learns from the event's id the id of each notification."""

from __future__ import annotations

from ostler.book import Arrange

from .events import AssetChanged, NotificationRequested, ReportReady, SlaBreached, SlaBreachWarning, TicketChanged
from .fixtures.happenings import Handover, ReportDone, SlaTimer, TicketChange
from .fixtures.sending import Notify
from .model import actions

TICKET_READS = ("ticket_id", "actor", "kind", "changes", "comment.internal", "comment.body", "comment.mentions",
                "snapshot.title", "snapshot.customer_id", "snapshot.assignee_id", "snapshot.watcher_ids")
SLA_READS = ("ticket_id", "timer", "team", "assignee", "title")


class AServiceAsks(Arrange[Notify]):
    does = ("Another service calls SendNotification. The dispatcher hears the notification.requested it publishes and "
            "notifies every recipient the user service knows, the service itself left out.")
    carries = actions.DeliverRequest
    heard = NotificationRequested
    reads = ("recipients", "kind", "title", "body", "ticket_id", "asset_id", "actor")


class ATicketOpens(Arrange[TicketChange]):
    does = "Someone opens a ticket. Its customer, assignee and watchers hear it was opened, the opener left out."
    carries = actions.HearTicketChange
    heard = TicketChanged
    reads = TICKET_READS


class ATicketIsCommentedOn(Arrange[TicketChange]):
    does = ("Someone comments on a ticket. The people the comment mentions hear of it first, then the ticket's parties; "
            "an internal comment reaches staff only.")
    carries = actions.HearTicketChange
    heard = TicketChanged
    reads = TICKET_READS


class ATicketMoves(Arrange[TicketChange]):
    does = ("Someone changes a ticket. A new assignee hears it is theirs; a new status reaches every party. The person "
            "who made the change hears nothing.")
    carries = actions.HearTicketChange
    heard = TicketChanged
    reads = TICKET_READS


class ATimerNearsBreach(Arrange[SlaTimer]):
    does = "A ticket's timer nears its due time. The team's lead and the ticket's assignee are warned."
    carries = actions.HearBreachWarning
    heard = SlaBreachWarning
    reads = SLA_READS


class ATimerBreaches(Arrange[SlaTimer]):
    does = "A ticket's timer passes its due time. The team's lead and the ticket's assignee are told."
    carries = actions.HearBreach
    heard = SlaBreached
    reads = SLA_READS


class AnAssetChangesHands(Arrange[Handover]):
    does = "Someone hands an asset to a person. The new holder hears it is theirs, unless they took it themselves."
    carries = actions.HearHandover
    heard = AssetChanged
    reads = ("asset_id", "actor", "changes", "snapshot.name")


class AReportIsReady(Arrange[ReportDone]):
    does = "A report finishes building. Each person it is for hears it is ready."
    carries = actions.HearReportReady
    heard = ReportReady
    reads = ("report_id", "kind", "recipients")


OUTSIDE = (AServiceAsks, ATicketOpens, ATicketIsCommentedOn, ATicketMoves, ATimerNearsBreach, ATimerBreaches,
           AnAssetChangesHands, AReportIsReady)
