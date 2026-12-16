"""The stored events as a lifecycle: the scenes a reader meets, and what a caller does in each, over the API and at a
prompt."""

from __future__ import annotations

import uuid
from collections.abc import Callable
from datetime import date

from ostler.book import Axes, Scene

from ...shared.cast import ALICE
from ..api.health.endpoint import Health
from ..api.read_events.endpoint import ReadEvents
from ..cli.handle.action import OrderPlaced
from ..cli.handle.command import Handle
from ..cli.serve.command import Serve
from ..cli.usage.action import UsageArgs
from ..cli.usage.command import Usage
from .records import Detail, EventRecord
from .state import EventLog

TODAY = date(2026, 12, 3)


def placed(today: date) -> tuple[object, ...]:
    order = str(uuid.uuid4())
    return (OrderPlaced(EventRecord(order, "OrderPlaced", "com.example.orders", Detail(order))),)


def scene(model: EventLog) -> str:
    return "stored" if len(model.own(EventLog.events)) else "none made"


CALLS: dict[str, Callable[[EventLog], object]] = {
    "read the events": lambda m: ReadEvents(by=ALICE), "read the events signed out": lambda m: ReadEvents(by=None),
    "ask whether the API is up": lambda m: Health(),
    "type viewer alone": lambda m: Usage(UsageArgs()), "type an unknown command": lambda m: Usage(UsageArgs("lst")),
    "start the API with no setting": lambda m: Serve(), "start the handler with no setting": lambda m: Handle(),
}

SCENES = (
    Scene("none made", "the play put no event on the bus yet", lambda today: ()),
    Scene("stored", "an order placed elsewhere arrived on the bus and the handler stored it", placed),
)

MATRICES = (
    Axes[EventLog]("event", TODAY, SCENES, CALLS, scene, state_of=lambda m, r: "stored",
                   entities=lambda m: m.own(EventLog.events)),
)
