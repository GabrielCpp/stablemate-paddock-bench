from typing import Literal

from ostler.servicebook import Answer, Command, OneOf


class Help(Answer, code=0, shape="Store the events of the company bus and serve them"):
    pass


class UnknownCommand(Answer, code=1, shape='Error: unknown command "<word>" for "viewer"'):
    pass


class UnknownFlag(Answer, code=1, shape="Error: unknown flag: <option>"):
    pass


class Viewer(Command):
    """Shows its help, and refuses a line that names no command of the program."""

    typed = "viewer"
    word: Literal["missing", "unknown", "an unknown option"] = OneOf(
        "missing", "unknown", "an unknown option", alone="the person types it", code="viewer/main.go::rootCommand")
    source = "viewer/main.go::main"

    def result(self) -> Help | UnknownCommand | UnknownFlag:
        if self.word == "missing":
            return Help()
        if self.word == "unknown":
            return UnknownCommand()
        return UnknownFlag()
