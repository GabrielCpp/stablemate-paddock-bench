"""The world every other journey stands on: the standing accounts sign in, the bus carries an event to the dispatcher,
and the dispatcher writes a notification a person can read."""

from __future__ import annotations

from datetime import date

from ostler.book import Journey

from .endpoints import ListUnread
from .fixtures import page, report
from .model.cast import MORGAN
from .outside import AReportIsReady


class TheDispatcherDelivers(Journey):
    """A report finishes for Morgan, and the notification it brings is at the top of his unread list."""

    def steps(self, today: date):
        yield AReportIsReady(report("RP-0001", "health-check", ("morgan",)))
        yield ListUnread(page(), by=MORGAN)


HEALTH = (TheDispatcherDelivers,)
