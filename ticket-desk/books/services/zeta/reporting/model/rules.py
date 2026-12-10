"""Why the reporting service says no. Each message is the one the service sends, word for word."""

from __future__ import annotations

from typing import Any

from ostler.book import Actor, Code, Rule

from ..fixtures.schedule import Schedule
from .cast import ADMIN_ROLE, STAFF, role_of
from .records import KINDS

CRON_CHARACTERS = "0123456789*/-"


def valid_cron(expr: str | None) -> bool:
    """Five fields split on white space, each a comma list of parts made of digits, `*`, `/` and `-` only. The values
    are not held to their ranges."""
    fields = (expr or "").split()
    if len(fields) != 5:
        return False
    return all(part and not part.strip(CRON_CHARACTERS) for field in fields for part in field.split(","))


def _not_staff(a: Any, s: Any, by: Actor | None) -> bool:
    return role_of(by) not in STAFF


def _not_admin(a: Any, s: Any, by: Actor | None) -> bool:
    return role_of(by) != ADMIN_ROLE


not_signed_in = Rule[Any, Any]("missing credentials", lambda a, s, by: by is None, Code.UNAUTHENTICATED,
                               why="Every call of the desk's services passes the same interceptor, which asks for a bearer token before any handler runs.")
staff_only = Rule[Any, Any]("reports are for IT staff", _not_staff, Code.PERMISSION_DENIED,
                            why="A report counts every customer's tickets and every agent's load, so only the desk's own staff read one.")
admin_only = Rule[Any, Any]("only an admin manages reports", _not_admin, Code.PERMISSION_DENIED,
                            why="A schedule or a run sends a report to people, so only an admin starts one; an agent reads reports but sends none.")
kind_unknown = Rule[Any, Any]("kind must be queue, workload or sla", lambda a, s, by: a.kind not in KINDS, Code.INVALID_ARGUMENT)
cron_malformed = Rule[Schedule, Any]("cron must be five fields: minute hour day month weekday",
                                     lambda a, s, by: not valid_cron(a.cron), Code.INVALID_ARGUMENT,
                                     why="The scheduler reads the five fields of a cron in UTC; the check holds the form only, so a value out of its range is kept and never fires.")
schedule_not_found = Rule[Schedule, Any]("scheduled report {id} not found", lambda a, s, by: (a.id or "") not in s.schedules,
                                         Code.NOT_FOUND)
