from __future__ import annotations

from ostler.book import STDERR, Command, Exit, Field, Object, Str
from ostler.book.command import Positional

from .action import AskForNoCommand


class Usage(Command):
    does = "Refuse a call that names neither list nor send."
    program = "evctl"
    argv = (Positional("word"),)
    args = Object("UsageArgs", word=Field(Str(classes={"a word with a space": "list all", "an empty word": ""}), required=False, does="the first word typed after evctl"))
    answers = (Exit(2, STDERR, "the usage line when evctl is typed alone, or the unknown word and the two commands it knows when the word is neither"),)
    carries = AskForNoCommand
    source = ("evctl/main.go::main",)
