from __future__ import annotations

from ostler.book import STDERR, Command, Exit, Field, Lines, Object, Refusal, Refusals, Str
from ostler.book.command import Positional

from .action import AskForNoCommand


class Usage(Command):
    does = "Print the commands the viewer has, or refuse a word that is none of them."
    program = "viewer"
    argv = (Positional("word"),)
    args = Object("UsageArgs", word=Field(Str(classes={"a word with a space": "serve now"}), required=False, does="the first word typed after viewer"))
    answers = (Exit(0, Lines(), "the help text, when viewer is typed alone"),
               Exit(1, STDERR, "the unknown word, and the call that prints the help"))
    refusals = Refusals(unknown_flag=Refusal("Error: unknown flag: --a-flag-no-command-has", 1))
    carries = AskForNoCommand
    source = ("viewer/main.go::rootCommand", "viewer/main.go::main")
