from datetime import date

from ostler.book import Journey

from ..endpoints import CreateScheduledReport, DeleteScheduledReport, ListScheduledReports
from ..fixtures import yearly
from ..model.cast import ADMIN


class ScheduleTheNewYearReports(Journey):
    """Ada, the admin, prepares the year's review. She schedules the queue report for Morgan, the lead, on New Year's
    morning, the SLA report an hour later for Morgan and Alex, and a workload report nobody is told of yet. All three
    are listed, oldest first. She drops the SLA one, finds the other two still listed, and dropping the SLA one again
    is turned away."""

    def steps(self, today: date):
        backlog = yearly("queue")
        targets = yearly("sla", hour=7, recipients=("morgan", "alex"))
        load = yearly("workload", hour=8, recipients=())
        yield CreateScheduledReport(backlog, by=ADMIN)
        yield CreateScheduledReport(targets, by=ADMIN)
        yield CreateScheduledReport(load, by=ADMIN)
        yield ListScheduledReports(by=ADMIN)
        yield DeleteScheduledReport(targets, by=ADMIN)
        yield ListScheduledReports(by=ADMIN)
        yield DeleteScheduledReport(targets, by=ADMIN)
