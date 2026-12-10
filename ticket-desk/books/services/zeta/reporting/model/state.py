"""The reporting service's state: the schedules a play made and the results it wrote. A call with no credential is
turned away before any of it is read."""

from __future__ import annotations

from typing import cast

from ostler.book import Collection, State, Unique

from . import rules
from .records import ReportResult, ScheduledReport


class Reporting(State):
    rules = (rules.not_signed_in,)
    schedules = Collection(ScheduledReport, Unique("id"))
    results = Collection(ReportResult, Unique("id"))

    def rows(self) -> tuple[ScheduledReport, ...]:
        """The schedules, as the admin's list of every schedule shows them."""
        return tuple(self.schedules)

    def row(self, entity: object) -> ScheduledReport:
        return cast(ScheduledReport, entity)
