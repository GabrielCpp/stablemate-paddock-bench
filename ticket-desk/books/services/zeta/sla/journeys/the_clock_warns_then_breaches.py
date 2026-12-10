from datetime import date

from ostler.book import Journey

from ..endpoints import GetAttainment, GetTicketSla
from ..fixtures import handed_to, kept_by, opened, resolution_of, response_of, solved, taken_on
from ..model.cast import ALEX, CASEY
from ..outside import Answers, Breaches, DueTimeArrives, HandsToTeam, Moves, Opens, WarningTimeArrives, Warns


class TheClockWarnsThenBreaches(Journey):
    """Casey opens three tickets in a row. Alex answers the one about her laptop at once. Nobody picks up the other
    two. Four fifths of the printer ticket's resolution target go by, and the clock warns about that timer alone.
    Then the first answer to her email ticket comes due, and the clock records the breach. The breach raises the
    ticket to high priority, so both of its timers move to the targets of high, and the response timer keeps its
    breach. The laptop ticket, answered in time, is untouched. Alex finally hands the email ticket to the late team,
    works it and resolves it. The team's attainment for the week counts one response breached and one resolution
    on target."""

    def steps(self, today: date):
        laptop = opened("Laptop will not start")
        printer = opened("Printer queue shows an error", "other", "low")
        mail = opened("Email client keeps crashing", "software")
        for ticket in (laptop, printer, mail):
            yield Opens(ticket)
        yield Answers(laptop)
        yield WarningTimeArrives(resolution_of(printer))
        yield Warns(resolution_of(printer))
        yield GetTicketSla(printer, by=CASEY)
        yield DueTimeArrives(response_of(mail))
        yield Breaches(response_of(mail))
        yield GetTicketSla(mail, by=ALEX)
        yield GetTicketSla(laptop, by=ALEX)
        yield HandsToTeam(handed_to(mail, "late"))
        yield Moves(taken_on(mail))
        yield Moves(solved(mail))
        yield GetAttainment(kept_by("late"), by=ALEX)
