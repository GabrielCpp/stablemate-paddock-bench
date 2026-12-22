from enum import StrEnum

from ostler.servicebook import InBrowser, State
from services.event_viewer.shared.flags import show_detail


class PageFlag(State):
    """The page's own copy of the flag, which the flag service changes at once."""

    where = InBrowser("the page")
    copy_of = show_detail

    class Value(StrEnum):
        ON = "on"
        OFF = "off"
        UNREACHABLE = "unreachable"
