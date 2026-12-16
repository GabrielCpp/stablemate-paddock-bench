"""The setting both commands of the viewer ask for first. The surface types every command with no setting at all."""

from __future__ import annotations

from typing import Any

from ostler.book import Rule
from ostler.book.status import Exited

NO_TABLE = Rule[Any, Any]("Error: EVENTS_TABLE is required", lambda a, s, by: True, Exited(1))
