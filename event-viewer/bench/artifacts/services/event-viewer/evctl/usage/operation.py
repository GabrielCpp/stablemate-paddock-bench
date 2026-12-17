from ostler.book import Answer, Command
from ...shared.actors import operator
from .action import FindCommand, NoWord, UnknownWord

class RunNothing(Command):
    """Refuses a call that names no command, and lists the two there are."""
    words = ""
    by = operator
    does = FindCommand
    answers = (Answer(2, refuses=NoWord),)
    source = "evctl/main.go::main"

class RunUnknownWord(Command):
    """Refuses a word that is neither list nor send."""
    words = "{word}"
    by = operator
    does = FindCommand
    answers = (Answer(2, refuses=UnknownWord),)
    source = "evctl/main.go::main"
