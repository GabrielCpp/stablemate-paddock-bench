from datetime import date

from ostler.book import Journey

from .endpoints import CreateScheduledReport, DeleteScheduledReport, GetQueueReport, ListScheduledReports
from .fixtures import long_ago, queue, yearly
from .model.cast import ADMIN, ALEX


class TheDeskAnswers(Journey):
    """What every other journey stands on. Alex the agent can read a report, which reaches the user and ticket
    services as Alex, and the admin can keep a schedule, see it listed and drop it again."""

    def steps(self, today: date):
        yield GetQueueReport(queue(long_ago()), by=ALEX)
        probe = yearly("queue")
        yield CreateScheduledReport(probe, by=ADMIN)
        yield ListScheduledReports(by=ADMIN)
        yield DeleteScheduledReport(probe, by=ADMIN)
