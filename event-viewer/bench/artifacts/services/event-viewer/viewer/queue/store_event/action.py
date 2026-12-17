from ostler.book import Action, Rule
from ...model.records import Event

class MissingName(Rule):
    """The message lacks its id, its source or its type."""
    message = "id, source and detail-type are required"
    source = "viewer/message.go::validate"
    def broken(self, records, asked) -> bool:
        return not (asked.id and asked.source and asked.type)

class DetailNotAnObject(Rule):
    """The message's detail is not a set of named values."""
    message = "detail must be a JSON object"
    source = "viewer/message.go::validate"
    def broken(self, records, asked) -> bool:
        return not isinstance(asked.detail, dict)

class StoreEvent(Action):
    """Keeps an event once, however often it is delivered."""
    takes = {"id": Event.id, "type": Event.type, "source": Event.source, "detail": Event.detail}
    rules = (MissingName, DetailNotAnObject)
    source = "viewer/message.go::Process"
    def change(self, records, asked):
        if records.all(Event, id=asked.id):
            return records
        return records.add(Event, id=asked.id, type=asked.type, source=asked.source,
                           detail=asked.detail)
