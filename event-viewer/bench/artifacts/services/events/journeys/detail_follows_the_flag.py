from datetime import date
from uuid import uuid4

from ostler.book import Journey
from ostler.book.dependencies import SetFlag

from ..cast import VI
from ..endpoints import ReadEvents
from ..model.actions import OrderPlaced
from ..model.dependencies import SHOW_EVENT_DETAIL
from ..model.events import OrderPlacedEvent
from ..model.records import Detail, EventRecord
from ..screens import OpenEventList


class DetailFollowsTheFlag(Journey):
    """An order arrives on the bus. Vi reads the list with the detail flag on and sees what the order carried, through
    the API and on the page in the Detail column, then with it off and sees the same event without its detail."""

    def steps(self, today: date):
        order = str(uuid4())
        yield OrderPlaced(EventRecord(order, OrderPlacedEvent.name, OrderPlacedEvent.source, Detail(order)))
        yield SetFlag(SHOW_EVENT_DETAIL, "on", for_=VI)
        yield ReadEvents(by=VI)
        yield OpenEventList(by=VI)
        yield SetFlag(SHOW_EVENT_DETAIL, "off", for_=VI)
        yield ReadEvents(by=VI)
        yield OpenEventList(by=VI)
