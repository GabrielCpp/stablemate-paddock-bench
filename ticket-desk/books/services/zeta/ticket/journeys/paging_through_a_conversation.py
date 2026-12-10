from datetime import date

from ostler.book import Journey

from ..endpoints import AddComment, AssignTicket, CreateTicket, ListComments, ListHistory, SearchTickets
from ..fixtures import assign, comment, paging, search, tagged
from ..model.cast import ALEX, CASEY, MORGAN
from ..model.state import token_at


class PagingThroughAConversation(Journey):
    """Casey and Alex go back and forth on a ticket; Casey attaches a photo of the door. Morgan reads the conversation one comment a page, following each
    page's token to the last page, which has none; then the history, two entries a page. A token the service never
    issued is refused, and a search for nothing is refused too."""

    def steps(self, today: date):
        badge = tagged("badge", title="Badge does not open the door")
        yield CreateTicket(badge, by=CASEY)
        yield AssignTicket(assign(badge, "alex"), by=ALEX)
        yield AddComment(comment(badge, "Which door?"), by=ALEX)
        yield AddComment(comment(badge, "The second floor one.", attachment_ids=("AT-2",)), by=CASEY)
        yield AddComment(comment(badge, "Reset it, try again."), by=ALEX)
        yield ListComments(paging(badge, 1), by=MORGAN)
        yield ListComments(paging(badge, 1, token_at(1)), by=MORGAN)
        yield ListComments(paging(badge, 1, token_at(2)), by=MORGAN)
        yield ListComments(paging(badge, 2, token_at(3)), by=MORGAN)
        yield ListHistory(paging(badge, 2), by=MORGAN)
        yield ListHistory(paging(badge, 2, token_at(2)), by=MORGAN)
        yield ListComments(paging(badge, 1, "not-a-token"), by=MORGAN)
        yield SearchTickets(search(""), by=MORGAN)
        yield SearchTickets(search("badge", page_size=1), by=MORGAN)
