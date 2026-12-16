from __future__ import annotations

from datetime import date
from uuid import uuid4

from ostler.book import Journey
from ostler.book.dependencies import Answers, SetFlag

from ....shared.cast import ALICE, VI
from ...cli.handle.action import OrderPlaced
from ...model.dependencies import JWKS, SHOW_EVENT_DETAIL, SIGN_IN
from ...model.events import OrderPlacedEvent
from ...model.records import Detail, EventRecord
from .endpoint import ReadEvents


class SignInDown(Journey):
    """The sign-in service fails to give its keys. Alice reads the list and the API answers 503 sign-in unavailable,
    since it cannot check the token."""

    estimate_s = 20

    def steps(self, today: date):
        yield Answers(SIGN_IN, "GET", JWKS, status=503)
        yield ReadEvents(by=ALICE)


class DetailFollowsTheReadersFlag(Journey):
    """An order arrives on the bus. Vi reads the list with the detail flag on and gets what the order carried, then with it
    off and gets the same event without its detail."""

    estimate_s = 20

    def steps(self, today: date):
        order = str(uuid4())
        yield OrderPlaced(EventRecord(order, OrderPlacedEvent.name, OrderPlacedEvent.source, Detail(order)))
        yield SetFlag(SHOW_EVENT_DETAIL, "on", for_=VI)
        yield ReadEvents(by=VI)
        yield SetFlag(SHOW_EVENT_DETAIL, "off", for_=VI)
        yield ReadEvents(by=VI)
