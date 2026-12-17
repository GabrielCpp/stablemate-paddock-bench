from ostler.book import Action, From, Gives, Newest
from ..state.detail_flag import DetailFlag
from ..state.stored_events import StoredEvents
from .check_sign_in import CheckSignIn

class ListEvents(Action):
    """Reads the newest events, with the detail of each for a reader whose flag is on."""
    reader = From(CheckSignIn)
    stored = Newest(StoredEvents, "unreachable", most=20,
                    code=("viewer/server.go::eventLimit", "viewer/store.go::Latest"))
    flag = From(DetailFlag, code="viewer/flags.go::ShowDetail")
    source = "viewer/server.go::events"

    def result(reader, stored, flag):
        if reader != "signed in":
            return reader
        if stored == "unreachable":
            return Gives("store unreachable")
        return Gives("the events", events=stored, detail=flag == "on" and stored != "none",
                     detail_unavailable=flag == "unknown")
