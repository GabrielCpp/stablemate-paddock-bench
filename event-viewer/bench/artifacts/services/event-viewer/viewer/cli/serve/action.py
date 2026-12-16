from __future__ import annotations

from typing import Any

from ostler.book import Action, Actor, Rule, Transaction
from ostler.book.status import Exited

from ...model.state import EventLog
from ..settings import NO_TABLE

NO_SIGN_IN = Rule[Any, Any]("Error: AUTH0_DOMAIN is required", lambda a, s, by: False, Exited(1))


class StartApi(Action[None, EventLog]):
    """Whoever runs the viewer starts the events API. It stops at the first setting it misses."""

    rules = (NO_TABLE, NO_SIGN_IN)

    @staticmethod
    def reduce(a: None, s: EventLog, by: Actor | None) -> Transaction:
        return Transaction(says=())
