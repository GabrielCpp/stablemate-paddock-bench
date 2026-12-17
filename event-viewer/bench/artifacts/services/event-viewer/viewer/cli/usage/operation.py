from ostler.book import Answer, Command
from ....shared.actors import operator
from .action import FindCommand, UnknownWord

class ShowHelp(Command):
    """Lists the program's commands."""
    words = ""
    by = operator
    answers = (Answer(0, "Store the events of the company bus and serve them"),)
    source = "viewer/main.go::rootCommand"

class RunUnknownWord(Command):
    """Refuses a word that is no command, and says where the help is."""
    words = "{word}"
    by = operator
    does = FindCommand
    answers = (Answer(1, refuses=UnknownWord),)
    source = "viewer/main.go::main"
