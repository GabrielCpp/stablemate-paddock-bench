from typing import Literal

from ostler.servicebook import Answer, Command, OneOf, Setting
from services.event_viewer.infra.delivery.resource import EventsQueue
from services.event_viewer.infra.storage.resource import EventsTable
from services.event_viewer.viewer.viewer import UnknownFlag


class UnknownHandleCommand(Answer, code=1, shape='Error: unknown command "<word>" for "viewer handle"'):
    pass


class HandleTableRequired(Answer, code=1, shape="Error: EVENTS_TABLE is required"):
    pass


class QueueRequired(Answer, code=1, shape="Error: EVENTS_QUEUE_URL is required"):
    pass


class Polling(Answer, code=0, shape="polling <queue>", stays_open=True):
    pass


class ViewerHandle(Command):
    """Starts the queue handler and runs until it is stopped."""

    typed = "viewer handle"
    extra: Literal["nothing", "a word", "an unknown option"] = OneOf(
        "nothing", "a word", "an unknown option", alone="the person types it", code="viewer/handle.go::handleCommand")
    table: Literal["given", "empty", "missing"] = Setting(
        "EVENTS_TABLE", of=EventsTable, code="viewer/handle.go::handle")
    queue: Literal["given", "empty", "missing"] = Setting(
        "EVENTS_QUEUE_URL", of=EventsQueue, code="viewer/handle.go::handle")
    source = "viewer/handle.go::handle"

    def result(self) -> UnknownHandleCommand | UnknownFlag | HandleTableRequired | QueueRequired | Polling:
        if self.extra == "a word":
            return UnknownHandleCommand()
        if self.extra == "an unknown option":
            return UnknownFlag()
        if self.table != "given":
            return HandleTableRequired()
        if self.queue != "given":
            return QueueRequired()
        return Polling()
