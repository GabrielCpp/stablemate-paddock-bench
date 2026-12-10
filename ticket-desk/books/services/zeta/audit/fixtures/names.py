"""Names and moments a fixture writes down.

Every object and actor a journey or a scene names gets a tail of eight hex characters. The audit log is never wiped
and keeps every event earlier runs and earlier worlds placed, so a list asked about a name of its own holds only what
this world placed. The tail is the same for one name within one world, so a step replayed on the model alone names
what the same step names on the app, and changes when the surface starts a new world, so a replay on the app finds no
copy an earlier world left. The book writes the tail itself and does not leave it to a minted `Id`, because a minted
value is one name for the whole run and every replay would pile its events onto the same object."""

from __future__ import annotations

import hashlib
import re
from datetime import date, timedelta
from uuid import uuid4

RUN = uuid4().hex
_WORLD = [0]


def new_world() -> None:
    _WORLD[0] += 1


def unique(name: str) -> str:
    tail = hashlib.sha256(f"{RUN}:{_WORLD[0]}:{name}".encode()).hexdigest()[:8]
    return f"{name}-{tail}"


def spoken(text: str) -> str:
    """A text as a reader is told it: a name with the tail `unique` gave it, as the book wrote it."""
    return re.sub(r"-[0-9a-f]{8}\b", "", text)


def moment(today: date, days: int, hour: int, minute: int = 0) -> str:
    """A moment `days` from the model's day, at `hour`:`minute` UTC, as the event carries it."""
    return f"{(today + timedelta(days=days)).isoformat()}T{hour:02d}:{minute:02d}:00Z"
