from datetime import date

from ostler.book import Journey

from ..endpoints import ListNotifications, ListUnread, MarkRead
from ..fixtures import notes_of, page, report
from ..model.cast import DANA, MORGAN
from ..outside import AReportIsReady


class AReportReachesItsReaders(Journey):
    """The weekly backlog report finishes for Morgan, Dana and a name nobody goes by. Morgan and Dana each find it
    unread at the top of their inbox, and the unknown name gets nothing. Dana marks hers read: it leaves her unread
    list and stays in her inbox, while Morgan's is still unread."""

    def steps(self, today: date):
        ready = report("RP-8101", "weekly-backlog", ("morgan", "dana", "nobody-goes-by-this"))
        yield AReportIsReady(ready)
        yield ListUnread(page(), by=DANA)
        yield MarkRead(notes_of("dana", ready), by=DANA)
        yield ListUnread(page(), by=DANA)
        yield ListNotifications(page(), by=DANA)
        yield ListUnread(page(), by=MORGAN)
