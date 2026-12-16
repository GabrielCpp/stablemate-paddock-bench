"""What a reader's call answers from the stored events."""

from __future__ import annotations

from typing import Any

from ostler.book import Action, Actor, Rule, Show
from ostler.book.dependencies import Request

from ...model.dependencies import JWKS, SHOW_EVENT_DETAIL, SIGN_IN
from ...model.records import EventRecord, Listing, Row
from ...model.state import EventLog

LIMIT = 20

SIGN_IN_DOWN = Rule[Any, Any]("sign-in unavailable",
                              lambda a, s, by: s.answer(SIGN_IN, "GET", JWKS).status != 200, 503)


def newest(s: EventLog) -> list[EventRecord]:
    return list(s.own(EventLog.events))[::-1][:LIMIT]


class ListNewestEvents(Action[None, EventLog]):
    """A reader lists the 20 newest events, newest first. The detail of each shows only when the flag is on for the reader.
    The API fetches the sign-in service's keys to check the reader's token, and refuses the read when that fetch fails."""

    reads = (SHOW_EVENT_DETAIL,)
    calls = (Request(SIGN_IN, "GET", JWKS),)
    rules = (SIGN_IN_DOWN,)

    @staticmethod
    def reduce(a: None, s: EventLog, by: Actor | None) -> Show:
        shown = s.flag(SHOW_EVENT_DETAIL, by) == "on"
        return Show(Listing(tuple(Row(e.id, e.type, e.sent_from, e.detail if shown else None) for e in newest(s))))
