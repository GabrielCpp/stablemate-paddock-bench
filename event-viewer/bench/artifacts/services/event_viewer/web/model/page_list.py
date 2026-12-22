from enum import StrEnum

from ostler.servicebook import InBrowser, State


class PageList(State):
    """What the page read last. It is lost when the page is closed or loaded again."""

    where = InBrowser("the page")

    class Value(StrEnum):
        NOTHING = "nothing read yet"
        ROWS = "rows"
        ROWS_NO_DETAIL = "rows with details unavailable"
        EMPTY = "an empty list"
        EMPTY_NO_DETAIL = "an empty list with details unavailable"
