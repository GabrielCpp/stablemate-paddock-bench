from ostler.book import InBrowser, State

class PageList(State):
    """What the page read last. It is lost when the page is closed or loaded again."""
    where = InBrowser("the page")
    permitted = ("nothing read yet", "rows", "rows with details unavailable", "an empty list",
                 "an empty list with details unavailable")
