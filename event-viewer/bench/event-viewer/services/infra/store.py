"""The bus events arrive on, the queues they wait in and the table they are kept in."""

from __future__ import annotations

from ostler.book import Grant, Resource

from .roles import HandlerRole, ServerRole


class CompanyBus(Resource):
    """The bus every service of the company puts its events on. A rule sends each of them to the viewer's queue."""

    kind = "bus"
    name = "company-bus"
    source = ("infra/bus.tf",)


class EveryEvent(Resource):
    """The rule on the company bus that matches every event and hands it to the viewer's queue."""

    kind = "rule"
    name = "all-events"
    source = ("infra/bus.tf",)


class EventsQueue(Resource):
    """Where an event waits until the handler stores it. An event the handler fails on once moves to the dead-letter queue."""

    kind = "queue"
    name = "event-viewer-events"
    grants = (
        Grant(HandlerRole, "sqs:ReceiveMessage"),
        Grant(HandlerRole, "sqs:DeleteMessage"),
        Grant("the event bus", "sqs:SendMessage", within="from the rule all-events"),
    )
    source = ("infra/bus.tf", "infra/access.tf")


class DeadLetters(Resource):
    """Where a message the handler could not store ends."""

    kind = "queue"
    name = "event-viewer-dead-letter"
    source = ("infra/bus.tf",)


class EventsTable(Resource):
    """Where the viewer keeps each event. The server only reads it and the handler only writes it."""

    kind = "table"
    name = "event-viewer-events"
    grants = (Grant(ServerRole, "dynamodb:Query"), Grant(HandlerRole, "dynamodb:PutItem"))
    source = ("infra/store.tf", "infra/access.tf")
