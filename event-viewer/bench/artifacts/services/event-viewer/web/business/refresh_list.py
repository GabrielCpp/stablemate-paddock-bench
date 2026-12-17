from ostler.book import Action, From, Gives, Writes
from ..state.page_flag import PageFlag
from ..state.page_list import PageList
from ..surface.api.forward_events import ForwardEvents
from .keep_signed_in import KeepSignedIn

class RefreshList(Action):
    """Reads the events again every five seconds, and keeps the last ones read when that fails."""
    reader = From(KeepSignedIn)
    answer = From(ForwardEvents, "unreachable", code="web/src/routes/+page.svelte::refresh")
    before = From(PageList, code="web/src/lib/list.js::failed")
    flag = From(PageFlag, code="web/src/routes/+page.svelte::watchFlag")
    source = ("web/src/routes/+page.svelte", "web/src/lib/list.js::answered",
              "web/src/lib/list.js::detailText")

    def result(reader, answer, before, flag):
        if reader == "must sign in" or reader == "sign-in failed":
            return reader
        column = flag == "on"
        if reader == "no token" or answer == "unreachable" or answer.code != 200:
            rows = "none" if before == "nothing read yet" else "those read before"
            return Gives("the list", now=before, server_down=True, column=column, rows=rows,
                         in_detail="as read before")
        now = "an empty list" if answer.events == "none" else "rows"
        if answer.detailUnavailable:
            now = f"{now} with details unavailable"
        return (Gives("the list", now=now, server_down=False, column=column, rows=answer.events,
                      in_detail="the detail" if answer.detail else "…"),
                Writes(PageList, now))
