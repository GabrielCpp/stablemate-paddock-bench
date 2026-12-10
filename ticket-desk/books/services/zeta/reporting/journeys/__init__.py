"""The stories a person lives through at the reporting desk."""

from .read_the_desk import ReadTheDesk
from .run_a_report_now import RunAReportNow
from .schedule_the_new_year_reports import ScheduleTheNewYearReports
from .wrong_turns import WrongTurns

ALL = (ScheduleTheNewYearReports, ReadTheDesk, RunAReportNow, WrongTurns)
