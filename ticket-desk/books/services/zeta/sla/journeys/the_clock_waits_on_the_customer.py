from datetime import date

from ostler.book import Journey

from ..endpoints import GetAttainment, GetTicketSla
from ..fixtures import asked, handed_to, kept_by, last_month, opened, since, solved
from ..model.cast import ALEX, CASEY
from ..outside import HandsToTeam, Moves, Opens, Reopens, Replies


class TheClockWaitsOnTheCustomer(Journey):
    """Casey's second monitor stays dark. Alex hands her ticket to the workbench team and asks her which dock she
    uses: while the ticket waits on her, its resolution timer is paused and the clock says so. Casey answers, the
    ticket goes back into progress and the timer runs again. Alex resolves it, and the team's attainment for the week
    shows one response and one resolution on target, as it does for the day; a window that ended a week ago shows
    nothing. Casey finds the screen dark again the next morning and reopens the ticket: its resolution timer starts
    again and leaves the figures, while the response it already got still counts."""

    def steps(self, today: date):
        ticket = opened("Second monitor not detected")
        yield Opens(ticket)
        yield HandsToTeam(handed_to(ticket, "workbench"))
        yield Moves(asked(ticket))
        yield GetTicketSla(ticket, by=ALEX)
        yield Replies(ticket)
        yield GetTicketSla(ticket, by=CASEY)
        yield Moves(solved(ticket))
        yield GetAttainment(kept_by("workbench"), by=ALEX)
        yield GetAttainment(kept_by("workbench", "day"), by=ALEX)
        yield GetAttainment(since("workbench", today), by=ALEX)
        yield GetAttainment(last_month("workbench", today), by=ALEX)
        yield Reopens(ticket)
        yield GetTicketSla(ticket, by=ALEX)
        yield GetAttainment(kept_by("workbench", "month"), by=ALEX)
