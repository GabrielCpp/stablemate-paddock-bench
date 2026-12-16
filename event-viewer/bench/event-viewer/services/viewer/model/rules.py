"""The refusal every read of the viewer's API shares."""

from __future__ import annotations

from typing import Any

from ostler.book import Endpoint, Rule

UNAUTHORIZED = Rule[Endpoint, Any]("unauthorized", lambda call, s, by: bool(getattr(type(call), "auth", ())) and by is None, 401)
