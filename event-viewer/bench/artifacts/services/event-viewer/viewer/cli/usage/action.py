from ostler.book import Action, Field, Rule

class UnknownWord(Rule):
    """The word typed is no command of the program."""
    message = 'Error: unknown command "{word}" for "viewer"\nRun \'viewer --help\' for usage.'
    source = "viewer/main.go::main"
    def broken(self, records, asked) -> bool:
        return asked.word not in ("serve", "handle", "help", "completion")

class FindCommand(Action):
    """Looks for the command a word names."""
    takes = {"word": Field(str)}
    rules = (UnknownWord,)
    source = "viewer/main.go::rootCommand"
    def change(self, records, asked):
        return records
