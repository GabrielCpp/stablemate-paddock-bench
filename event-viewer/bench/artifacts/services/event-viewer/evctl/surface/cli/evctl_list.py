from ostler.book import Answer, Command, From, OneOf, Setting
from ....shared.actors import reader
from ....viewer.surface.api.read_events import ReadEvents
from ...business.read_newest import ReadNewest

class EvctlList(Command):
    """Prints the newest events, one line each, and only those of one type when it is given."""
    typed = "evctl list"
    takes = {"--type": ReadNewest.type, "EVCTL_TOKEN": reader}
    options = OneOf("understood", "not understood", alone="the person types them",
                    code="evctl/main.go::list")
    address = Setting("EVCTL_API_URL", OneOf("an address", "not an address", of=ReadEvents),
                      code="evctl/main.go::list")
    read = From(ReadNewest)
    source = "evctl/main.go::list"

    def result(options, address, read):
        if options == "not understood":
            return Answer(2, "usage: evctl list [--type TYPE]")
        if address == "missing" or address == "empty":
            return Answer(2, "EVCTL_API_URL is not set: give it the events API address")
        if address == "not an address":
            return Answer(1, "<why it is no address>")
        if read == "unreachable":
            return Answer(1, "the events API did not answer: <why>")
        if read == "not a list of events":
            return Answer(1, "the events API answered something that is not a list of events: <why>")
        if read == "refused":
            return Answer(1, f"the events API answered {read.code}: {read.said}")
        if read.events == "none":
            return Answer(0, "no line")
        return Answer(0, "a line per event: <id> <type> <source>", events=read.events)
