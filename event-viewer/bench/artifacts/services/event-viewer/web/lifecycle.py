"""What a reader does with the page, before and after an event is stored."""

from __future__ import annotations

from datetime import date

from ostler.book import Axes, Needs, Scene

from ..shared.cast import ALICE
from .model.records import STORED, Page
from .ui.event_list.action import Looked
from .ui.event_list.screen import OpenEventList


def scene(model: Page) -> str:
    return "stored" if len(model.lines) else "none made"


def open_list(model: Page) -> OpenEventList:
    return OpenEventList(Looked(next((line.id for line in model.lines), None)), by=ALICE)


MATRICES = (
    Axes[Page](
        "page", date(2026, 12, 3),
        (Scene("none made", "the play put no event on the bus yet", lambda today: ()),
         Scene("stored", "the viewer stored the event of an order", lambda today: (Needs(STORED, "stored"),))),
        {"open the event list": open_list}, scene, state_of=lambda m, line: "stored", entities=lambda m: m.lines,
    ),
)
