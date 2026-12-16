from __future__ import annotations

from collections.abc import Iterable
from datetime import date

from ostler.book import Journey, Needs, OwnerRefused
from ostler.book.dependencies import Answers

from ....shared.cast import ALICE
from ....viewer.model.dependencies import JWKS, SIGN_IN
from ...model.records import STORED
from .endpoint import ForwardEvents


class TheBrowserAsksForTheEvents(Journey):
    """The viewer holds an event. Alice's browser asks the web server for the events and gets the viewer's answer. A
    request with no token is refused. When the sign-in service fails to give its keys, the viewer's refusal comes through."""

    given = (Needs(STORED, "stored"),)
    alone = True
    estimate_s = 30

    def steps(self, today: date) -> Iterable[object]:
        yield ForwardEvents(by=ALICE)
        yield OwnerRefused(ForwardEvents(by=None))
        yield Answers(SIGN_IN, "GET", JWKS, status=503)
        yield OwnerRefused(ForwardEvents(by=ALICE))
