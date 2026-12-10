"""The refusals of the viewer's API."""

from __future__ import annotations

from typing import Any

from ostler.book import Endpoint, Rule

from .dependencies import JWKS, SIGN_IN

UNAUTHORIZED = Rule[Endpoint, Any]("unauthorized", lambda call, s, by: bool(getattr(type(call), "auth", ())) and by is None, 401)
SIGN_IN_DOWN = Rule[Any, Any]("sign-in unavailable",
                              lambda a, s, by: s.answer(SIGN_IN, "GET", JWKS).status != 200, 503)
