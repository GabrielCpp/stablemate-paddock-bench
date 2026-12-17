from ostler.book import Action, Nothing, OneOf, Refuses, Writes
from ....infra.storage.resource import EventsTable
from ...model.records import Event

class StoreEvent(Action):
    """Keeps an event once, however often it is delivered."""
    message = OneOf("an event", "not JSON", "no id", "no source", "no detail-type",
                    "a detail that is no object", of=Event,
                    code=("viewer/message.go::Parse", "viewer/message.go::validate"))
    kept = OneOf("not yet", "already", "cannot be kept", of=EventsTable, code="viewer/store.go::Put")
    source = "viewer/message.go::Process"

    def result(message, kept):
        if message == "not JSON":
            return Refuses("<why it is not JSON>")
        if message == "a detail that is no object":
            return Refuses("detail must be a JSON object")
        if message != "an event":
            return Refuses("id, source and detail-type are required")
        if kept == "cannot be kept":
            return Refuses("<why the table did not take it>")
        if kept == "already":
            return Nothing("the event is listed once")
        return Writes(Event, to=EventsTable)
