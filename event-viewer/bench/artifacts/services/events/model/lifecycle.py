"""The stored events as a lifecycle: the scenes a reader meets, and what a reader does in each."""

from __future__ import annotations

import uuid
from collections.abc import Callable
from datetime import date

from ostler.book import Axes, Scene

from ..cast import ALICE
from .actions import OrderPlaced
from .records import Detail, EventRecord
from .state import EventLog

TODAY = date(2026, 12, 3)


def placed(today: date) -> tuple[object, ...]:
    order = str(uuid.uuid4())
    return (OrderPlaced(EventRecord(order, "OrderPlaced", "com.example.orders", Detail(order))),)


def scene(model: EventLog) -> str:
    return "stored" if len(model.own(EventLog.events)) else "none made"


def reads() -> dict[str, Callable[[EventLog], object]]:
    from ..endpoints import ReadEvents

    return {"read the events": lambda m: ReadEvents(by=ALICE), "read the events signed out": lambda m: ReadEvents(by=None)}


SCENES = (
    Scene("none made", "the play put no event on the bus yet", lambda today: ()),
    Scene("stored", "an order placed elsewhere arrived on the bus and the handler stored it", placed),
)

MATRICES = (
    Axes[EventLog]("event", TODAY, SCENES, reads(), scene, state_of=lambda m, r: "stored",
                   entities=lambda m: m.own(EventLog.events)),
)
