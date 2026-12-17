from ostler.book import InMemory, State
from ...infra.programs.resource import ViewerApi
from ...shared.vendors import show_detail

class DetailFlag(State):
    """The API's copy of the flag, which the flag service keeps up to date. It is lost on a restart."""
    where = InMemory(ViewerApi)
    copy_of = show_detail
    permitted = ("on", "off", "unknown")
