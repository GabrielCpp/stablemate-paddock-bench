from ostler.book import Action, Field, Rule

class NoWord(Rule):
    """Nothing was typed after the program's name."""
    message = "usage: evctl list [--type TYPE] | evctl send --order ID"
    source = "evctl/main.go::main"
    def broken(self, records, asked) -> bool:
        return asked.word is None

class UnknownWord(Rule):
    """The word typed is no command of the program."""
    message = "unknown command {word}: evctl knows list and send"
    source = "evctl/main.go::main"
    def broken(self, records, asked) -> bool:
        return asked.word not in ("list", "send")

class FindCommand(Action):
    """Looks for the command a word names."""
    takes = {"word": Field(str, required=False)}
    rules = (NoWord, UnknownWord)
    source = "evctl/main.go::main"
    def change(self, records, asked):
        return records
