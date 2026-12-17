from ostler.book import Answer, Command, OneOf, Setting
from ....infra.delivery.resource import EventsQueue
from ....infra.storage.resource import EventsTable

class ViewerHandle(Command):
    """Starts the queue handler and runs until it is stopped."""
    typed = "viewer handle"
    extra = OneOf("nothing", "a word", "an unknown option", alone="the person types it",
                  code="viewer/handle.go::handleCommand")
    table = Setting("EVENTS_TABLE", of=EventsTable, code="viewer/handle.go::handle")
    queue = Setting("EVENTS_QUEUE_URL", of=EventsQueue, code="viewer/handle.go::handle")
    source = "viewer/handle.go::handle"

    def result(extra, table, queue):
        if extra == "a word":
            return Answer(1, 'Error: unknown command "<word>" for "viewer handle"')
        if extra == "an unknown option":
            return Answer(1, "Error: unknown flag: <option>")
        if table != "given":
            return Answer(1, "Error: EVENTS_TABLE is required")
        if queue != "given":
            return Answer(1, "Error: EVENTS_QUEUE_URL is required")
        return Answer(0, "polling <queue>", stays_open=True)
