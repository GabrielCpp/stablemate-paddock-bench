"""The answer and the rule every zeta service gives at its gate. Each service mounts the same interceptor,
`internal/auth/interceptor.go`, ahead of its handlers: a call with no bearer token never reaches the service."""

from __future__ import annotations

from typing import Any

from ostler.book import Answer, Code, Rule, STATUS, State

MISSING_CREDENTIALS = "missing credentials"

NOT_SIGNED_IN = Answer(Code.UNAUTHENTICATED, STATUS, "no bearer token came with the call",
                       why="The interceptor turns the call away before any handler runs, so the service reads nothing.")

not_signed_in = Rule[Any, State](MISSING_CREDENTIALS, lambda a, s, by: by is None, Code.UNAUTHENTICATED,
                                 why="Every call names a caller; the gate refuses a call that names nobody before the service sees it.")
