from ostler.book import InBrowser, State
from ...shared.vendors import show_detail

class PageFlag(State):
    """The page's own copy of the flag, which the flag service changes at once."""
    where = InBrowser("the page")
    copy_of = show_detail
    permitted = ("on", "off", "unreachable")
