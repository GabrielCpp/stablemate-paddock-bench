from __future__ import annotations

from datetime import date
from typing import Iterable

from ostler.book import Journey

from ..commands import List, Send
from ..model.fixtures import ListArgs, SendArgs


class ListAndSend(Journey):
    """A person lists the events through the API, then puts an order on the bus."""

    alone = True

    def steps(self, today: date) -> Iterable[object]:
        return (List(ListArgs()), Send(SendArgs()))
