from datetime import date

from ostler.book import Journey

from ..endpoints import ListNotifications, ListUnread
from ..fixtures import moved, opened, page, updated
from ..model.cast import BLAIR, DANA, MORGAN
from ..outside import ATicketMoves, ATicketOpens


class ATicketsPartiesHearOfIt(Journey):
    """Dana opens a ticket that Alex is assigned and Morgan watches. Alex and Morgan hear it was opened; Dana, who opened
    it, does not. Alex starts work on it, and Dana and Morgan hear its new status, Dana by SMS too, as a customer. Morgan
    then hands it to Blair, who alone hears it is now hers."""

    def steps(self, today: date):
        title = "Laptop fan is loud"
        yield ATicketOpens(opened("TD-8201", title, customer="dana", by="dana", assignee="alex", watchers=("morgan",)))
        yield ATicketMoves(updated("TD-8201", title, customer="dana", by="alex", assignee="alex", watchers=("morgan",),
                                   moves=(moved("status", "open", "in_progress"),)))
        yield ListUnread(page(), by=DANA)
        yield ATicketMoves(updated("TD-8201", title, customer="dana", by="morgan", assignee="blair",
                                   watchers=("morgan",), moves=(moved("assignee_id", "alex", "blair"),)))
        yield ListNotifications(page(), by=BLAIR)
        yield ListNotifications(page(), by=MORGAN)
