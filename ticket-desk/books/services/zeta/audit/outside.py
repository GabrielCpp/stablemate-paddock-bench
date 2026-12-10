"""What other services announce on the bus, each heard by the audit ingest. The surface places the event on the
`ticket-desk` bus as its emitter would, and the run reads the entry back until the ingest has written it."""

from __future__ import annotations

from ostler.book import Arrange

from . import events
from .fixtures.heard import AssetChange, NotificationSent, ReportReady, SlaAlert, TicketChange, Upload, UserChange
from .model import actions

PLACED = ("audit/handlers/ingest.go::Ingest.Handle", "audit/service/service.go::Service.Ingest",
          "audit/domain/event.go::Translate")
CHANGED = ("actor", "request_id", "changes", "occurred_at")


class TicketChangeHeard(Arrange[TicketChange]):
    does = "The ticket service's stream announces that someone created, changed or commented on a ticket."
    carries = actions.RecordTicketChange
    heard = events.TicketChanged
    reads = ("ticket_id", "kind", "comment_id", "comment.author", "comment.internal") + CHANGED
    source = PLACED


class UserChangeHeard(Arrange[UserChange]):
    does = "The user service's stream announces that someone changed a user's profile."
    carries = actions.RecordUserChange
    heard = events.UserChanged
    reads = ("sub",) + CHANGED
    source = PLACED


class AssetChangeHeard(Arrange[AssetChange]):
    does = "The asset service's stream announces that someone changed an asset."
    carries = actions.RecordAssetChange
    heard = events.AssetChanged
    reads = ("asset_id",) + CHANGED
    source = PLACED


class SlaWarningHeard(Arrange[SlaAlert]):
    does = "The SLA clock warns that a ticket's timer is about to breach."
    carries = actions.RecordSlaAlert
    heard = events.SlaBreachWarning
    reads = ("ticket_id", "timer", "due")
    source = PLACED


class SlaBreachHeard(Arrange[SlaAlert]):
    does = "The SLA clock announces that a ticket's timer breached."
    carries = actions.RecordSlaAlert
    heard = events.SlaBreached
    reads = ("ticket_id", "timer", "due")
    source = PLACED


class NotificationSentHeard(Arrange[NotificationSent]):
    does = "The notifications dispatcher announces that it delivered a notification."
    carries = actions.RecordNotificationSent
    heard = events.NotificationSentEvent
    reads = ("notification_id", "recipient", "kind", "channels", "ticket_id", "asset_id")
    source = PLACED


class ReportReadyHeard(Arrange[ReportReady]):
    does = "The reporting scheduler announces that a report is ready."
    carries = actions.RecordReportReady
    heard = events.ReportReadyEvent
    reads = ("report_id", "kind", "recipients")
    source = PLACED


class UploadHeard(Arrange[Upload]):
    does = "A file lands in the attachments bucket. The bus has no rule that takes this event to the audit queue, so "\
           "no run plays it: see DISAGREEMENTS.md, entry 1."
    carries = actions.RecordUpload
    heard = events.ObjectCreated
    reads = ("object.key", "object.size")
    source = PLACED


ALL = (TicketChangeHeard, UserChangeHeard, AssetChangeHeard, SlaWarningHeard, SlaBreachHeard, NotificationSentHeard,
       ReportReadyHeard, UploadHeard)
