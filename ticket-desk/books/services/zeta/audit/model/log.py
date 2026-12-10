"""How the service finds and pages the events a list asks for, as the model reads it."""

from __future__ import annotations

import base64
import binascii
import re
from datetime import datetime, timedelta
from typing import Any

from .records import AuditEventRecord, instant
from .state import AuditLog

DEFAULT_WINDOW = timedelta(days=7)
DEFAULT_SIZE = 25
MAX_SIZE = 100


def _within(e: AuditEventRecord, now: datetime, lo: datetime | None, hi: datetime | None) -> bool:
    at = e.moment(now)
    return (lo is None or at >= lo) and (hi is None or at <= hi)


def find(s: AuditLog, q: Any) -> list[AuditEventRecord]:
    """An object, named by its kind and its id, is read whole or within the window asked; else an actor's trail; else
    every event of a window that ends now and spans seven days unless the call bounds it. The other filters then keep
    the events that match each one given, and the events come oldest first."""
    now = s.now()
    lo = instant(q.from_) if q.from_ else None
    hi = instant(q.to) if q.to else None
    kind, ident, actor, action = q.object_kind or "", q.object_id or "", q.actor or "", q.action or ""
    events = list(s.events)
    if kind and ident:
        rows = [e for e in events if e.object_kind == kind and e.object_id == ident and _within(e, now, lo, hi)]
    elif actor:
        rows = [e for e in events if e.actor == actor and _within(e, now, lo, hi)]
    else:
        hi = hi or now
        lo = lo or hi - DEFAULT_WINDOW
        rows = [e for e in events if _within(e, now, lo, hi)]
    kept = [e for e in rows
            if (not action or e.action == action) and (not actor or e.actor == actor)
            and (not kind or e.object_kind == kind) and (not ident or e.object_id == ident)]
    return sorted(kept, key=AuditEventRecord.order)


def token_at(offset: int) -> str:
    """The token of the page that starts at `offset`, as the service makes it."""
    return base64.urlsafe_b64encode(f"o:{offset}".encode()).decode().rstrip("=")


def offset_of(token: str) -> int | None:
    if not token:
        return 0
    if "=" in token:
        return None
    try:
        raw = base64.b64decode(token + "=" * (-len(token) % 4), altchars=b"-_", validate=True).decode()
    except (binascii.Error, ValueError):
        return None
    if not raw.startswith("o:") or not re.fullmatch(r"[+-]?[0-9]+", raw[2:]):
        return None
    n = int(raw[2:])
    return n if n >= 0 else None


def size_of(requested: int | None) -> int:
    n = requested or 0
    if n <= 0:
        return DEFAULT_SIZE
    return min(n, MAX_SIZE)


def page(rows: list[AuditEventRecord], size: int | None, token: str | None) -> tuple[list[AuditEventRecord], str]:
    offset = offset_of(token or "") or 0
    limit = size_of(size)
    if offset >= len(rows):
        return [], ""
    end = offset + limit
    if end >= len(rows):
        return rows[offset:], ""
    return rows[offset:end], token_at(end)
