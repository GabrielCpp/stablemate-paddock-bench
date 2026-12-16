"""What the viewer keeps for one event that came in on the bus, and what a reader sees listed."""

from __future__ import annotations

import uuid
from collections.abc import Iterable
from dataclasses import dataclass
from typing import Any, ClassVar

from ostler.book import Actor, Fixture


class Order:
    """An order of the orders service. The viewer stores no order; it shows the id an event carries."""


@dataclass(frozen=True)
class Detail:
    orderId: str


@dataclass(frozen=True)
class EventRecord(Fixture):
    source: ClassVar[tuple[str, ...]] = ("viewer/message.go::Process", "viewer/store.go::Put", "viewer/store.go::Latest")
    id: str
    type: str
    sent_from: str
    detail: Detail

    @classmethod
    def examples(cls, state: Any, by: Actor | None) -> Iterable[EventRecord]:
        order = str(uuid.uuid4())
        yield cls(order, "OrderPlaced", "com.example.orders", Detail(order))

    def __str__(self) -> str:
        return f"{self.type} {self.detail.orderId[:8]}"


@dataclass(frozen=True)
class Row:
    id: str
    type: str
    source: str
    detail: Detail | None
    storedAt: None = None


@dataclass(frozen=True)
class Listing:
    events: tuple[Row, ...]
    detailUnavailable: None = None
