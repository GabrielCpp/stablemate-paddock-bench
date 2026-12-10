from datetime import date

from ostler.book import Journey, Relates

from ..endpoints import GetAgentWorkload, GetQueueReport, GetSlaReport
from ..fixtures import ending_long_ago, long_ago, queue, sla
from ..fixtures.window import A_DAY_LATER, A_MONTH_LATER, DESK_NOT_OPEN
from ..model.cast import ALEX
from .claims import adds_up, counts_nothing, ends_at, no_teams, period_is, thirty_days


class ReadTheDesk(Journey):
    """Alex, an agent, looks at how the desk is doing. The queue of the last thirty days adds up whichever way it is
    cut. A day from before the desk opened counts nothing, and the window comes back as asked; a window given only its
    end starts thirty days earlier. The workload lists each agent holding active work once, by id. The SLA attainment
    of the last thirty days lists each team once, and for the day before the desk opened, nobody."""

    def steps(self, today: date):
        month = GetQueueReport(queue(), by=ALEX)
        yield month
        yield Relates("each breakdown of the queue adds up to the total", (month,), adds_up)
        yield Relates("the default window is the thirty days before now", (month,), thirty_days)
        quiet = GetQueueReport(queue(long_ago()), by=ALEX)
        yield quiet
        yield Relates("a day before the desk opened counts no ticket", (quiet,), counts_nothing)
        yield Relates("the window comes back as asked", (quiet,), period_is(DESK_NOT_OPEN, A_DAY_LATER))
        ended = GetQueueReport(queue(ending_long_ago()), by=ALEX)
        yield ended
        yield Relates("a window given only its end starts thirty days before it", (ended,), thirty_days)
        yield Relates("the end comes back as asked", (ended,), ends_at(A_MONTH_LATER))
        yield GetAgentWorkload(by=ALEX)
        yield GetSlaReport(sla(), by=ALEX)
        before = GetSlaReport(sla(long_ago()), by=ALEX)
        yield before
        yield Relates("no timer stopped before the desk opened", (before,), no_teams)
