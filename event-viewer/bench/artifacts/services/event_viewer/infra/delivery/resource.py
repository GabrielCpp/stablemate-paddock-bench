from ostler.servicebook import Grant, Resource
from services.event_viewer.infra.programs.resource import ViewerHandler


class EventsDeadLetters(Resource):
    """Keeps each event the viewer could not store, for somebody to look at."""

    kind = "queue"
    source = "infra/bus.tf::aws_sqs_queue.dead_letter"


class EventsQueue(Resource):
    """Holds each event until the viewer stores it. One failed try puts the event aside."""

    kind = "queue"
    sends_to = {"delivered": ViewerHandler, "failed once": EventsDeadLetters}
    allows = (Grant("events.amazonaws.com", "send"), Grant(ViewerHandler, "receive", "delete"))
    source = "infra/bus.tf::aws_sqs_queue.events"


class CompanyBus(Resource):
    """Carries what happens in every service of the company, and copies all of it to the viewer."""

    kind = "bus"
    sends_to = {"every event": EventsQueue}
    source = "infra/bus.tf::aws_cloudwatch_event_bus.company"
