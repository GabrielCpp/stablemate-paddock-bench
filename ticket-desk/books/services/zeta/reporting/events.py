"""What the reporting service puts on the `ticket-desk` bus."""

from __future__ import annotations

from ostler.book import Field, Id, List, Object, Str

from ostler.book import Event

from .model.records import ReportResult


class ReportReady(Event):
    """A report was produced, by a run or by a schedule firing, and its recipients may read it."""

    name = "report.ready"
    source = "zeta.reporting"
    detail = Object("ReportReady",
                    report_id=Field(Id(ReportResult, Str())),
                    kind=Field(Str()),
                    recipients=Field(List(Str()), does="the subs to tell; a run sent with none tells the admin who ran it"))


ALL = (ReportReady,)
