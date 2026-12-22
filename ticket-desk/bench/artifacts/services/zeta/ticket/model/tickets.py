from datetime import datetime
from enum import StrEnum

from ostler.servicebook import Field, Opaque, Record, State
from services.zeta.infra.storage import TicketsTable


class Ticket(Record):
    """Something a person asked IT to do."""

    id = Opaque(why="the service counts them")
    title = Field(str, least=1, most=120)
    description = Field(str)
    updatedAt = Opaque(datetime, why="the service reads its own clock")


class StoredTickets(State[Ticket, TicketsTable]):
    """Every ticket of the company."""

    class Value(StrEnum):
        ABSENT = "absent"
        KEPT = "kept"
