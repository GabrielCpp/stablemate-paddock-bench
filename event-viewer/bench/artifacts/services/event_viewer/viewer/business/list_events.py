from __future__ import annotations

from typing import Literal, assert_never

from ostler.servicebook import Action, From, Gives
from services.event_viewer.viewer.business.check_sign_in import CheckSignIn, NotSignedIn, SignedIn, SignInUnreachable
from services.event_viewer.viewer.model.detail_flag import DetailFlag
from services.event_viewer.viewer.model.stored_events import StoredEvents


class Listing(Gives):
    empty: bool
    detail: bool
    detail_unavailable: bool


class StoreUnreachable(Gives):
    pass


class ListEvents(Action):
    """Reads the newest events, with the detail of each for a reader whose flag is on."""

    type Outcome = Listing | StoreUnreachable | NotSignedIn | SignInUnreachable
    reader: CheckSignIn.Outcome = From(CheckSignIn)
    stored: StoredEvents.Value | Literal["unreachable"] = From(
        StoredEvents, "unreachable", code=("viewer/server.go::eventLimit", "viewer/store.go::Latest"))
    flag: DetailFlag.Value = From(DetailFlag, code="viewer/flags.go::ShowDetail")
    source = "viewer/server.go::events"

    def result(self) -> ListEvents.Outcome:
        match self.reader:
            case NotSignedIn() | SignInUnreachable():
                return self.reader
            case SignedIn():
                pass
            case _:
                assert_never(self.reader)
        if self.stored == "unreachable":
            return StoreUnreachable()
        empty = self.stored == "absent"
        return Listing(empty=empty, detail=self.flag == "on" and not empty, detail_unavailable=self.flag == "unknown")
