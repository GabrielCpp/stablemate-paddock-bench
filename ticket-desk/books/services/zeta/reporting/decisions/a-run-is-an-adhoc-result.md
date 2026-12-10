story: none
date: 2026-11-19
elements: RunReport, ReportResult
sources: reporting/service/service.go::Service.Run, reporting/service/service.go::Service.produce

A run produces the report of the last thirty days at once, as the read with no window would, and keeps it as a result under the schedule id `adhoc`. It tells its recipients on the bus that the report is ready. With no recipients it tells the admin who ran it, while a schedule made with no recipients tells nobody when it fires. A kind the service does not know is refused only when the report is built, after the admin check.
