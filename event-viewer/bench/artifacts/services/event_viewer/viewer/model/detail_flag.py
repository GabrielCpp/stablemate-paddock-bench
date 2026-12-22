from enum import StrEnum

from ostler.servicebook import InMemory, State
from services.event_viewer.infra.programs.resource import ViewerApi
from services.event_viewer.shared.flags import show_detail


class DetailFlag(State):
    """The API's copy of the flag, which the flag service keeps up to date. It is lost on a restart."""

    where = InMemory(ViewerApi)
    copy_of = show_detail

    class Value(StrEnum):
        ON = "on"
        OFF = "off"
        UNKNOWN = "unknown"
