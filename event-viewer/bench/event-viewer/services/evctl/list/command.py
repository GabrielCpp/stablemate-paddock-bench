from __future__ import annotations

from ostler.book import STDERR, Columns, Command, Exit, Field, Object, Passes, Refusal, Refusals, Str
from ostler.book.command import Flag as Option

from ...viewer.api.read_events.endpoint import ReadEvents
from .action import REFUSED, printed


class List(Command):
    does = ("Print the 20 newest events, newest first, one line each: the id, the type and the source. With --type, print "
            "only those of the 20 whose type is exactly the one given. EVCTL_API_URL is "
            "the address of the viewer's API and has no default. EVCTL_TOKEN is the reader's bearer token.")
    program = "evctl"
    argv = ("list", Option("--type", "type"))
    args = Object(
        "ListArgs",
        type=Field(Str(classes={"a type no event has": "OrderCancelled", "an empty type": ""}), required=False,
                   does="the only event type to print; every type is printed when it is left out or empty"),
    )
    answers = (Exit(0, Columns(Object("Line", id=Field(Str(), does="the id the bus gave the event"),
                                      type=Field(Str(), does="the event's type"),
                                      source=Field(Str(), does="where the event came from"))),
                    "one line per event, and nothing when none is stored or none has the type given"),
               Exit(1, STDERR, "the viewer did not answer, or did not answer 200: the events API answered, its status and its body"),
               Exit(2, STDERR, "the usage line, when a flag is unknown or --type has no value; or EVCTL_API_URL is not set"))
    refusals = Refusals(unknown_flag=Refusal("usage: evctl list [--type TYPE]", 2))
    carries = None
    passes = Passes(asks=lambda step: ReadEvents(by=step.by), derived=printed, refused=REFUSED)
    source = ("evctl/main.go::list",)
