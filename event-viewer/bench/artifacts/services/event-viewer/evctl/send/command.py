from __future__ import annotations

from ostler.book import STDERR, Command, Exit, Field, Lines, Object, Refusal, Refusals, Str
from ostler.book.command import Flag as Option

from .action import SendOrder


class Send(Command):
    does = ("Put one OrderPlaced event about the named order on the company bus, and print the id the bus gave it. "
            "EVCTL_BUS names the bus, company-bus when it is not set. The AWS variables say where the bus is.")
    program = "evctl"
    argv = ("send", Option("--order", "order"))
    args = Object("SendArgs", order=Field(Str(classes={"an order id with a space": "order 1", "an empty order id": "", "an order id of spaces": "   "}), required=False,
                                             does="the order id the event carries, as typed, even when it is empty; a call that gives none is refused"))
    answers = (Exit(0, Lines(opaque=("sent OrderPlaced on ",)), "the line sent OrderPlaced on the bus, with the event id"),
               Exit(1, STDERR, "the bus refused the event"),
               Exit(2, STDERR, "the usage line, when --order is left out or has no value, or a flag is unknown"))
    refusals = Refusals(unknown_flag=Refusal("usage: evctl send --order ID", 2))
    carries = SendOrder
    source = ("evctl/main.go::send",)
