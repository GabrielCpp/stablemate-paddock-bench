"""The refusals of the audit service, each with the message the service sends word for word."""

from __future__ import annotations

from typing import Any

from ostler.book import Code, Rule

from .log import offset_of
from .state import AuditLog

signed_in = Rule[Any, AuditLog](
    "missing credentials", lambda a, s, by: by is None, Code.UNAUTHENTICATED,
    why="Every call of the service passes the shared interceptor, which turns away a call that carries no bearer token.")

admin_only = Rule[Any, AuditLog](
    "only an admin reads the audit log", lambda a, s, by: by is not None and not getattr(by, "admin", False),
    Code.PERMISSION_DENIED,
    why="The log holds what every person and service did to every ticket, user and asset, before and after values "
        "included, so only an admin or another service reads it.")

page_token_known = Rule[Any, AuditLog](
    "invalid page token", lambda a, s, by: offset_of(a.page_token or "") is None, Code.INVALID_ARGUMENT,
    why="A page token is an offset the service issued; text it did not issue names no page.")


def _missing(a: Any, s: AuditLog, by: Any) -> bool:
    return not any(e.id == a.event_id and e.object_kind == (a.object_kind or "") and e.object_id == (a.object_id or "")
                   for e in s.events)


event_not_found = Rule[Any, AuditLog](
    "audit event {event_id} not found", _missing, Code.NOT_FOUND,
    why="An event is read through the object it is about: the service looks it up among that object's events, so an "
        "event named under another object is not found.")

READ = (signed_in, admin_only)
