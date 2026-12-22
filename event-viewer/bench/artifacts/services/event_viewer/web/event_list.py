from __future__ import annotations

from typing import assert_never

from ostler.servicebook import Call, From, GoesTo, Part, Screen, Shows
from services.event_viewer.shared.actors import reader
from services.event_viewer.viewer.read_events import newest
from services.event_viewer.web.business.keep_signed_in import MustSignIn, SignInFailed
from services.event_viewer.web.business.refresh_list import Empty, RefreshList, Rows, Unread
from services.event_viewer.web.model.page_list import PageList
from services.third_party.auth0.ui.sign_in.screen import SignInPage
from services.third_party.launchdarkly.flags.operation import ReadFlagsInBrowser, ReadFlagsOnceInBrowser
from services.third_party.launchdarkly.telemetry.operation import ReadGoals, ReportHealthInBrowser, ReportUseInBrowser


class EventList(Screen):
    """The newest events, one row each, read again every five seconds."""

    path = "/"
    by = reader
    reads = (Call(ReadFlagsInBrowser), Call(ReportUseInBrowser), Call(ReportHealthInBrowser), Call(ReadGoals),
             Call(ReadFlagsOnceInBrowser))

    title = Part("heading", "Events")
    server_down = Part("alert", "Can't reach the server. Retrying every 5 seconds.")
    details_down = Part("status", "Details unavailable: the flag service can't be reached.")
    empty = Part("paragraph", "No events yet.")
    table = Part("table", "Events")
    type = Part("columnheader", "Type", inside=table)
    origin = Part("columnheader", "Source", inside=table)
    stored = Part("columnheader", "Stored", inside=table)
    detail = Part("columnheader", "Detail")

    read: RefreshList.Outcome = From(RefreshList)
    source = "web/src/routes/+page.svelte"

    def result(self) -> GoesTo | Shows:
        if self.actor != reader:
            return GoesTo(SignInPage)
        match self.read:
            case MustSignIn():
                return GoesTo(SignInPage)
            case SignInFailed():
                return Shows("a blank page")
            case Unread():
                return self.failed(self.read.before, self.read.column)
            case Empty():
                if self.read.details_down:
                    return Shows(self.title, self.details_down, self.empty)
                return Shows(self.title, self.empty)
            case Rows():
                shown = [self.title, self.details_down] if self.read.details_down else [self.title]
                return self.listed(shown, self.read.column, newest, self.read.in_detail)
            case _:
                assert_never(self.read)

    def listed(self, shown: list[Part], column: bool, rows: object, in_detail: str) -> Shows:
        if not column:
            return Shows(*shown, self.table, rows=rows)
        return Shows(*shown, self.table, self.detail, rows=rows, in_detail=in_detail)

    def failed(self, before: PageList.Value, column: bool) -> Shows:
        shown = [self.title, self.server_down]
        if before == "rows with details unavailable" or before == "an empty list with details unavailable":
            shown.append(self.details_down)
        if before == "an empty list" or before == "an empty list with details unavailable":
            return Shows(*shown, self.empty)
        rows = "none" if before == "nothing read yet" else "those read before"
        return self.listed(shown, column, rows, "as read before")
