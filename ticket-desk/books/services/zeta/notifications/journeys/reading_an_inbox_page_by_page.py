from datetime import date

from ostler.book import Journey

from ..endpoints import ListNotifications, ListUnread
from ..fixtures import after, garbled, page, report
from ..model.cast import BLAIR, SERVICE, STRANGER
from ..outside import AReportIsReady


class ReadingAnInboxPageByPage(Journey):
    """Three reports finish for Blair. She reads her inbox one notification a page, newest first, following the page
    token past each one, then her unread list two at a time. A page token the service never wrote is refused, the
    service token has no inbox or unread list to read, and a forged token reads nothing."""

    def steps(self, today: date):
        for n in (1, 2, 3):
            yield AReportIsReady(report(f"RP-890{n}", "weekly-backlog", ("blair",)))
        yield ListNotifications(page(1), by=BLAIR)
        yield ListNotifications(after(1, 1), by=BLAIR)
        yield ListNotifications(after(2, 1), by=BLAIR)
        yield ListUnread(page(2), by=BLAIR)
        yield ListUnread(after(2, 2), by=BLAIR)
        yield ListNotifications(garbled(1), by=BLAIR)
        yield ListNotifications(page(), by=SERVICE)
        yield ListUnread(page(), by=SERVICE)
        yield ListUnread(page(), by=STRANGER)
