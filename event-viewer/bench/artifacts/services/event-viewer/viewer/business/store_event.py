from ostler.book import Action, From, Gives, OneOf, Writes
from ..state.stored_events import Event, StoredEvents

class StoreEvent(Action):
    """Keeps an event once, however often it is delivered."""
    message = OneOf("an event", "not JSON", "no id", "no source", "no detail-type",
                    "a detail that is no object", of=Event,
                    code=("viewer/message.go::Parse", "viewer/message.go::validate"))
    event = From(StoredEvents, "cannot be kept", code="viewer/store.go::Put")
    source = "viewer/message.go::Process"

    def result(message, event):
        if message == "not JSON":
            return Gives("refused", why="<why it is not JSON>")
        if message == "a detail that is no object":
            return Gives("refused", why="detail must be a JSON object")
        if message != "an event":
            return Gives("refused", why="id, source and detail-type are required")
        if event == "cannot be kept":
            return Gives("cannot be kept")
        if event == "kept":
            return Gives("kept before")
        return Gives("kept now"), Writes(StoredEvents, "kept")
