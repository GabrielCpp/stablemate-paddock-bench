from datetime import datetime
from enum import StrEnum

from ostler.servicebook import Field, Opaque, Record, State
from services.event_viewer.infra.storage.resource import EventsTable


class Event(Record):
    """Something that happened in the company, as the bus told it."""

    id = Field(str, least=1)
    type = Field(str, least=1)
    source = Field(str, least=1)
    detail = Field(dict)
    storedAt = Opaque(datetime, why="the handler reads its own clock")


class StoredEvents(State[Event, EventsTable]):
    """Every event the viewer has kept."""

    class Value(StrEnum):
        ABSENT = "absent"
        KEPT = "kept"
