"""The reporting service's calls."""

from . import reports, schedules
from .reports import GetAgentWorkload, GetQueueReport, GetSlaReport
from .schedules import CreateScheduledReport, DeleteScheduledReport, ListScheduledReports, RunReport

ALL = (*reports.ALL, *schedules.ALL)

__all__ = ["ALL", "CreateScheduledReport", "DeleteScheduledReport", "GetAgentWorkload", "GetQueueReport", "GetSlaReport",
           "ListScheduledReports", "RunReport"]
