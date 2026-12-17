from datetime import datetime
from ostler.book import Field, Opaque, Record
from ...infra.storage.resource import EventsTable

class Event(Record):
    """Something that happened in the company, as the bus told it."""
    id = Field(str, least=1)
    type = Field(str, least=1)
    source = Field(str, least=1)
    detail = Field(dict)
    storedAt = Opaque(datetime, why="the handler reads its own clock")
    read_by = "ReadEvents"
    kept_in = EventsTable
