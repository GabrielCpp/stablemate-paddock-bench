from ostler.book import Answer, Call, Command, Field, Unreachable
from ...shared.actors import reader
from ..model.dependencies import viewer
from .action import AskTheViewer, NoAddress

def lines(asked, read) -> list[str]:
    return [f"{event.id} {event.type} {event.source}" for event in read.events
            if not asked.type or event.type == asked.type]

class ListFromATerminal(Command):
    """Prints the newest events, one line each, and only those of one type when it is given."""
    words = "list --type {type}"
    by = reader
    takes = {"type": Field(str, required=False)}
    settings = {"EVCTL_API_URL": Field(str), "EVCTL_TOKEN": Field(reader)}
    does = AskTheViewer
    answers = (Answer(0, lines), Answer(2, refuses=NoAddress))
    calls = (Call(viewer, "ReadEvents", refused={
        "NotSignedIn": Answer(1, "the events API answered 401: unauthorized"),
        Unreachable: Answer(1, "the events API did not answer: {why}")}),)
    source = "evctl/main.go::list"
