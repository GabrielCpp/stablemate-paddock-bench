from ostler.book import Answer, Command, OneOf

class Evctl(Command):
    """Refuses a line that names no command of the program."""
    typed = "evctl"
    word = OneOf("missing", "unknown", alone="the person types it", code="evctl/main.go::main")
    source = "evctl/main.go::main"

    def result(word):
        if word == "missing":
            return Answer(2, "usage: evctl list [--type TYPE] | evctl send --order ID | evctl new-key")
        return Answer(2, "unknown command <word>: evctl knows list, send and new-key")
