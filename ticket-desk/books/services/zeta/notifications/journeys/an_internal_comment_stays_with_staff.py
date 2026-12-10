from datetime import date

from ostler.book import Journey

from ..endpoints import ListUnread
from ..fixtures import commented, page
from ..model.cast import CASEY, MORGAN
from ..outside import ATicketIsCommentedOn


class AnInternalCommentStaysWithStaff(Journey):
    """Alex leaves an internal note on Casey's ticket that mentions Casey and Morgan. Morgan, who is staff, hears he was
    mentioned; Casey hears nothing, because the note is not for customers. Alex then answers Casey in a public comment:
    Casey hears of it on her phone and by SMS, and Morgan, who watches the ticket, hears of it too."""

    def steps(self, today: date):
        title = "Second monitor stays dark"
        yield ATicketIsCommentedOn(commented("TD-8301", title, customer="casey", by="alex", assignee="alex",
                                             watchers=("morgan",), internal=True, mentions=("casey", "morgan"),
                                             body="The dock firmware is the likely cause."))
        yield ListUnread(page(), by=CASEY)
        yield ATicketIsCommentedOn(commented("TD-8301", title, customer="casey", by="alex", assignee="alex",
                                             watchers=("morgan",), body="We replaced the dock; please try again."))
        yield ListUnread(page(), by=CASEY)
        yield ListUnread(page(), by=MORGAN)
