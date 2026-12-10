from datetime import date

from ostler.book import Journey, Relates

from ..endpoints import RunReport
from ..fixtures import run
from ..model.cast import ADMIN
from .claims import payload_is_a_list, payload_keys


class RunAReportNow(Journey):
    """Ada, the admin, will not wait for a schedule. She runs the queue report for herself, the SLA report for Morgan
    and the workload report for herself. Each comes back at once under the schedule id adhoc, holding the report a
    reader would get with no window."""

    def steps(self, today: date):
        backlog = RunReport(run("queue"), by=ADMIN)
        yield backlog
        yield Relates("the queue payload is the queue report", (backlog,),
                      payload_keys("period", "total", "by_status", "by_category", "by_priority", "by_team"))
        targets = RunReport(run("sla", recipients=("morgan",)), by=ADMIN)
        yield targets
        yield Relates("the SLA payload is the SLA report", (targets,), payload_keys("period", "teams"))
        load = RunReport(run("workload"), by=ADMIN)
        yield load
        yield Relates("the workload payload is the list of agents", (load,), payload_is_a_list)
