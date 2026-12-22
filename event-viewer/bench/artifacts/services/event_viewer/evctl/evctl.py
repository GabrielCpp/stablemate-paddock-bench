from typing import Literal

from ostler.servicebook import Answer, Command, OneOf


class Usage(Answer, code=2, shape="usage: evctl list [--type TYPE] | evctl send --order ID | evctl new-key"):
    pass


class UnknownCommand(Answer, code=2, shape="unknown command <word>: evctl knows list, send and new-key"):
    pass


class Evctl(Command):
    """Refuses a line that names no command of the program."""

    typed = "evctl"
    word: Literal["missing", "unknown"] = OneOf(
        "missing", "unknown", alone="the person types it", code="evctl/main.go::main")
    source = "evctl/main.go::main"

    def result(self) -> Usage | UnknownCommand:
        if self.word == "missing":
            return Usage()
        return UnknownCommand()
