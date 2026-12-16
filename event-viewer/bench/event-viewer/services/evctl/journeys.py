from __future__ import annotations

from collections.abc import Iterable
from datetime import date

from ostler.book import Journey, Needs, OwnerRefused
from ostler.book.dependencies import Answers

from ..shared.cast import ALICE
from ..viewer.model.dependencies import JWKS, SIGN_IN
from .list.action import ListArgs
from .list.command import List
from .model import STORED
from .send.action import SendArgs
from .send.command import Send


class OrdersAtThePrompt(Journey):
    """The viewer holds an order's event. Alice prints the events, then those of orders placed, then those of a type no
    event has and sees nothing. She puts an order on the bus herself. When the sign-in service fails to give its keys, the
    viewer refuses the list and evctl says so."""

    given = (Needs(STORED, "stored"),)
    alone = True
    estimate_s = 30

    def steps(self, today: date) -> Iterable[object]:
        yield List(ListArgs(), by=ALICE)
        yield List(ListArgs(type="OrderPlaced"), by=ALICE)
        yield List(ListArgs(type="OrderCancelled"), by=ALICE)
        yield Send(SendArgs(), by=ALICE)
        yield Answers(SIGN_IN, "GET", JWKS, status=503)
        yield OwnerRefused(List(ListArgs(), by=ALICE))
