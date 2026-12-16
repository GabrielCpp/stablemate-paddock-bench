"""What evctl answers a person who names no command it has."""

from __future__ import annotations

from typing import Any

from ostler.book import Action, Actor, Rule, Transaction
from ostler.book.status import Exited

from ...shared.usage import UsageArgs
from ..model import Prompt

NO_COMMAND = Rule[Any, Prompt]("usage: evctl list [--type TYPE] | evctl send --order ID", lambda a, s, by: a.word is None, Exited(2))
UNKNOWN_COMMAND = Rule[Any, Prompt]("unknown command {word}: evctl knows list and send", lambda a, s, by: True, Exited(2))


class AskForNoCommand(Action[UsageArgs, Prompt]):
    """A person types evctl alone, or with a word that is none of its commands."""

    accept = UsageArgs
    rules = (NO_COMMAND, UNKNOWN_COMMAND)

    @staticmethod
    def reduce(a: UsageArgs, s: Prompt, by: Actor | None) -> Transaction:
        return Transaction(says=())
