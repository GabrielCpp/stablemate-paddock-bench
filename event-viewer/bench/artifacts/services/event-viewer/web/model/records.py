"""What the page shows of the viewer's events. The web service stores nothing: the page takes each event as the viewer's
book states it."""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from typing import Any

from ostler.book import Collection, Create, Foreign, State, Transaction, Unique, View

from ...viewer.model.records import EventRecord


@dataclass(frozen=True)
class Line:
    """One row of the page: the id the row carries, and the text of its cells."""

    id: str
    type: str
    source: str
    detail: str


class Page(State):
    lines = Collection(Line, Unique("id"))

    def rows(self) -> tuple[object, ...]:
        return ()


def take(state: Any, ident: str, view: View) -> Transaction:
    detail = json.dumps(asdict(view["detail"]), separators=(",", ":"))
    return Transaction(Create(state.lines, Line(ident, view["type"], view["source"], detail)))


STORED = Foreign(EventRecord, owner="services.event-viewer.viewer", reads=("type", "source", "detail"), takes=take)
