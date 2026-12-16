"""What evctl makes of the viewer's list of events."""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass
from typing import Any

from ostler.book import Actor, Fixture
from ostler.book.status import Exited

REFUSED = {401: Exited(1), 502: Exited(1), 503: Exited(1)}


@dataclass
class ListArgs(Fixture):
    type: str | None = None

    @classmethod
    def examples(cls, state: Any, by: Actor | None) -> Iterable[ListArgs]:
        return (ListArgs(), ListArgs(type="OrderPlaced"), ListArgs(type="OrderCancelled"))


def printed(body: dict[str, Any], step: Any) -> list[dict[str, str]]:
    """the id, type and source of each event the viewer answers, in its order, and only those of the type given"""
    wanted = step.given().type
    return [{"id": e["id"], "type": e["type"], "source": e["source"]} for e in body["events"] if not wanted or e["type"] == wanted]
