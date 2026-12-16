"""What a reader sees on opening the page."""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass
from typing import Any

from ostler.book import Action, Actor, Fixture, Show

from ...model.dependencies import SHOW_EVENT_DETAIL
from ...model.records import Line, Page


@dataclass
class Looked(Fixture):
    """The event whose row the reader reads."""

    id: str | None = None

    @classmethod
    def examples(cls, state: Any, by: Actor | None) -> Iterable[Looked]:
        return (Looked(line.id) for line in state.lines)


class LookAtTheEvents(Action[Looked, Page]):
    """The page lists the events the viewer answers. What an event carried shows only when the flag is on for the reader."""

    accept = Looked
    reads = (SHOW_EVENT_DETAIL,)

    @staticmethod
    def reduce(a: Looked, s: Page, by: Actor | None) -> Show:
        line = next((l for l in s.lines if l.id == a.id), None)
        if line is None or s.flag(SHOW_EVENT_DETAIL, by) == "on":
            return Show(line)
        return Show(Line(line.id, line.type, line.source, ""))
