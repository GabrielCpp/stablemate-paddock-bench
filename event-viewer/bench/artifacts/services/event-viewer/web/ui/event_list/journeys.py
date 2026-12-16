from __future__ import annotations

from collections.abc import Iterable
from datetime import date

from ostler.book import Journey, Needs
from ostler.book.dependencies import SetFlag

from ....shared.cast import VI
from ...api.events.endpoint import ForwardEvents
from ...model.dependencies import SHOW_EVENT_DETAIL
from ...model.records import STORED
from .action import Looked
from .screen import OpenEventList


class DetailFollowsTheFlag(Journey):
    """The viewer holds an order's event. Vi opens the page with the detail flag on and sees in the Detail column what the
    event carried, which the browser gets
    from the web server. They open it again with the flag off and see the same event without that column."""

    event = Needs(STORED, "stored")
    given = (event,)
    alone = True
    estimate_s = 45

    def steps(self, today: date) -> Iterable[object]:
        yield SetFlag(SHOW_EVENT_DETAIL, "on", for_=VI)
        yield OpenEventList(Looked(self.event.id), by=VI)
        yield ForwardEvents(by=VI)
        yield SetFlag(SHOW_EVENT_DETAIL, "off", for_=VI)
        yield OpenEventList(Looked(self.event.id), by=VI)
