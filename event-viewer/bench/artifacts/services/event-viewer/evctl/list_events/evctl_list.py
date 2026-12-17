from ostler.book import Answer, Command, Field, From, Impossible, Matches, OneOf, Option, Setting
from ...shared.actors import reader
from ...viewer.api.read_events.endpoint import ReadEvents
from ...viewer.model.records import Event

class EvctlList(Command):
    """Prints the newest events, one line each, and only those of one type when it is given."""
    typed = "evctl list"
    options = OneOf("understood", "not understood", alone="the person types them",
                    code="evctl/main.go::list")
    address = Setting("EVCTL_API_URL", OneOf("an address", "not an address", of=ReadEvents),
                      code="evctl/main.go::list")
    type = Option("--type", Matches(Event.type), default="every type", code="evctl/main.go::list")
    answer = From(ReadEvents, "unreachable", "not a list of events", code="evctl/main.go::list")
    settings = {"EVCTL_TOKEN": Field(reader)}
    source = "evctl/main.go::list"

    def result(options, address, type, answer):
        if options == "not understood":
            return Answer(2, "usage: evctl list [--type TYPE]")
        if address == "missing" or address == "empty":
            return Answer(2, "EVCTL_API_URL is not set: give it the events API address")
        if address == "not an address":
            return Answer(1, "<why it is no address>")
        if answer == "unreachable":
            return Answer(1, "the events API did not answer: <why>")
        if answer == "not a list of events":
            return Answer(1, "the events API answered something that is not a list of events: <why>")
        if answer.code != 200:
            return Answer(1, f"the events API answered {answer.code}: {answer.shape}")
        if type == "missing" or type == "empty":
            return Answer(0, "a line per event: <id> <type> <source>", events=answer.events)
        if type == "in the list" and answer.events == "none":
            return Impossible("an empty list holds no type")
        if type == "only past the cut" and answer.events != "21, the oldest cut":
            return Impossible("nothing was cut")
        if type == "in the list":
            return Answer(0, "a line per event: <id> <type> <source>", events="those of the type")
        return Answer(0, "no line")
