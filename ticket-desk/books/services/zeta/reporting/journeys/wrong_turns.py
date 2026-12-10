from datetime import date

from ostler.book import Journey

from ..endpoints import (CreateScheduledReport, DeleteScheduledReport, GetAgentWorkload, GetQueueReport, GetSlaReport,
                         ListScheduledReports, RunReport)
from ..fixtures import long_ago, queue, run, sla, unscheduled, with_cron, yearly
from ..model.cast import ADMIN, ALEX, CASEY


class WrongTurns(Journey):
    """The mistakes people make at the reporting desk. Casey, a customer, asks for each report and is told reports are
    for IT staff. Alex, an agent, tries to schedule, list, drop and run reports and is told only an admin manages them.
    The admin asks for a kind nobody defined, a cron of four fields and one with a word in it, and drops a schedule
    nobody made. A caller with no credential is turned away from every call before anything else is read. Then the
    admin gets it right, with a cron whose numbers lie past their range, which the service keeps."""

    def steps(self, today: date):
        yield GetQueueReport(queue(long_ago()), by=CASEY)
        yield GetAgentWorkload(by=CASEY)
        yield GetSlaReport(sla(long_ago()), by=CASEY)
        kept = yearly("queue")
        yield CreateScheduledReport(kept, by=ALEX)
        yield ListScheduledReports(by=ALEX)
        yield RunReport(run("queue"), by=ALEX)
        yield CreateScheduledReport(yearly("backlog"), by=ADMIN)
        yield CreateScheduledReport(with_cron("0 6 1 1"), by=ADMIN)
        yield CreateScheduledReport(with_cron("0 6 1 jan *"), by=ADMIN)
        yield RunReport(run("tickets"), by=ADMIN)
        yield DeleteScheduledReport(unscheduled(), by=ADMIN)
        yield GetQueueReport(queue(long_ago()), by=None)
        yield GetAgentWorkload(by=None)
        yield GetSlaReport(sla(long_ago()), by=None)
        yield ListScheduledReports(by=None)
        yield CreateScheduledReport(yearly("queue"), by=None)
        yield DeleteScheduledReport(unscheduled(), by=None)
        yield RunReport(run("queue"), by=None)
        yield CreateScheduledReport(kept, by=ADMIN)
        yield DeleteScheduledReport(kept, by=ALEX)
        odd = with_cron("99 99 99 99 99")
        yield CreateScheduledReport(odd, by=ADMIN)
        yield ListScheduledReports(by=ADMIN)
        yield DeleteScheduledReport(odd, by=ADMIN)
        yield DeleteScheduledReport(kept, by=ADMIN)
