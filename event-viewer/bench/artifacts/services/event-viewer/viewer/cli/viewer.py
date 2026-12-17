from ostler.book import Answer, Command, OneOf

class Viewer(Command):
    """Shows its help, and refuses a line that names no command of the program."""
    typed = "viewer"
    word = OneOf("missing", "unknown", "an unknown option", alone="the person types it",
                 code="viewer/main.go::rootCommand")
    source = "viewer/main.go::main"

    def result(word):
        if word == "missing":
            return Answer(0, "Store the events of the company bus and serve them")
        if word == "unknown":
            return Answer(1, 'Error: unknown command "<word>" for "viewer"')
        return Answer(1, "Error: unknown flag: <option>")
