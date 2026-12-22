from __future__ import annotations

from typing import Literal, assert_never

from ostler.servicebook import Action, From, Gives, Unreachable, Writes
from services.event_viewer.viewer.read_events import (
    EventsDetailUnknown,
    EventsListed,
    EventsWithDetail,
    NoEvents,
    NoEventsDetailUnknown,
    SignInUnavailable,
    StoreUnavailable,
    Unauthorized,
)
from services.event_viewer.web.business.keep_signed_in import (
    HasToken,
    KeepSignedIn,
    MustSignIn,
    NoToken,
    SignInFailed,
)
from services.event_viewer.web.forward_events import ForwardEvents, ViewerUnavailable
from services.event_viewer.web.model.page_flag import PageFlag
from services.event_viewer.web.model.page_list import PageList


class Unread(Gives):
    before: PageList.Value
    column: bool


class Empty(Gives):
    details_down: bool


class Rows(Gives):
    details_down: bool
    column: bool
    in_detail: Literal["the detail", "…"]


class RefreshList(Action):
    """Reads the events again every five seconds, and keeps the last ones read when that fails."""

    type Outcome = MustSignIn | SignInFailed | Unread | Empty | Rows
    reader: KeepSignedIn.Outcome = From(KeepSignedIn)
    answer: Literal["empty", "empty, details unknown", "detail", "rows", "rows, details unknown", "failed"] = From(
        ForwardEvents, Unreachable,
        collapse={
            "empty": (NoEvents,),
            "empty, details unknown": (NoEventsDetailUnknown,),
            "detail": (EventsWithDetail,),
            "rows": (EventsListed,),
            "rows, details unknown": (EventsDetailUnknown,),
            "failed": (Unauthorized, StoreUnavailable, SignInUnavailable, ViewerUnavailable, Unreachable),
        },
        code=("web/src/routes/+page.svelte::refresh", "web/src/lib/list.js::answered", "web/src/lib/list.js::detailText"))
    before: PageList.Value = From(PageList, code="web/src/lib/list.js::failed")
    flag: PageFlag.Value = From(PageFlag, code="web/src/routes/+page.svelte::watchFlag")
    source = "web/src/routes/+page.svelte"

    def result(self) -> RefreshList.Outcome | tuple[Empty | Rows, Writes]:
        match self.reader:
            case MustSignIn() | SignInFailed():
                return self.reader
            case NoToken():
                return Unread(before=self.before, column=self.flag == "on")
            case HasToken():
                pass
            case _:
                assert_never(self.reader)
        column = self.flag == "on"
        match self.answer:
            case "failed":
                return Unread(before=self.before, column=column)
            case "empty":
                return Empty(details_down=False), Writes(PageList, "an empty list")
            case "empty, details unknown":
                return Empty(details_down=True), Writes(PageList, "an empty list with details unavailable")
            case "detail":
                return Rows(details_down=False, column=column, in_detail="the detail"), Writes(PageList, "rows")
            case "rows":
                return Rows(details_down=False, column=column, in_detail="…"), Writes(PageList, "rows")
            case "rows, details unknown":
                return (Rows(details_down=True, column=column, in_detail="…"),
                        Writes(PageList, "rows with details unavailable"))
            case _:
                assert_never(self.answer)
