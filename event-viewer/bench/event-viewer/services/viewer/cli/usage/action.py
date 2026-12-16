"""What the viewer answers a person who names no command it has."""

from __future__ import annotations

from typing import Any

from ostler.book import Action, Actor, Rule, Transaction
from ostler.book.status import Exited

from ....shared.usage import UsageArgs
from ...model.state import EventLog

HELP = (
    "Store the events of the company bus and serve them", "",
    "Usage:", "  viewer [command]", "",
    "Available Commands:",
    "  handle      Start the queue handler that stores bus events",
    "  help        Help about any command",
    "  serve       Start the events API", "",
    "Flags:", "  -h, --help   help for viewer", "",
    'Use "viewer [command] --help" for more information about a command.',
)
UNKNOWN_COMMAND = Rule[Any, EventLog]('Error: unknown command "{word}" for "viewer"\nRun \'viewer --help\' for usage.',
                                      lambda a, s, by: bool(a.word), Exited(1))


class AskForNoCommand(Action[UsageArgs, EventLog]):
    """A person types viewer alone and reads what it can do, or types a word that is none of its commands."""

    accept = UsageArgs
    rules = (UNKNOWN_COMMAND,)

    @staticmethod
    def reduce(a: UsageArgs, s: EventLog, by: Actor | None) -> Transaction:
        return Transaction(says=HELP)
