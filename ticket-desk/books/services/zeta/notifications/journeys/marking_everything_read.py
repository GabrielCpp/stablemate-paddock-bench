from datetime import date

from ostler.book import Journey

from ..endpoints import ListUnread, MarkAllRead, MarkRead
from ..fixtures import notes_of, page, report
from ..model.cast import ALEX, DANA, SERVICE
from ..outside import AReportIsReady


class MarkingEverythingRead(Journey):
    """Two reports finish for Alex. Dana tries to mark Alex's notifications read and marks none. Alex marks everything
    read at once, and his unread list no longer holds either; marking them again marks nothing. The service token
    cannot mark anything, and nobody can without signing in."""

    def steps(self, today: date):
        first = report("RP-9001", "weekly-backlog", ("alex",))
        second = report("RP-9002", "monthly-sla", ("alex",))
        yield AReportIsReady(first)
        yield AReportIsReady(second)
        yield MarkRead(notes_of("alex", first, second), by=DANA)
        yield MarkAllRead(by=ALEX)
        yield ListUnread(page(), by=ALEX)
        yield MarkRead(notes_of("alex", first, second), by=ALEX)
        yield MarkAllRead(by=SERVICE)
        yield MarkRead(notes_of("alex", first), by=SERVICE)
        yield MarkAllRead(by=None)
        yield MarkRead(notes_of("alex", first), by=None)
