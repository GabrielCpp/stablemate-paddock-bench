"""The two evctl commands: what a person types and what it prints."""

from __future__ import annotations

from ostler.book import STDERR, Command, Exit, Field, Lines, Object, Refusal, Refusals, Str
from ostler.book.command import Flag as Option

from .model.actions import ListEvents, SendOrder


class List(Command):
    does = "Print the newest events, one line each: the id, the type and the source."
    program = "evctl"
    argv = ("list",)
    args = Object("ListArgs")
    answers = (Exit(0, Lines(opaque=("",)), "one line per event, newest first, as the events API holds them"),
               Exit(1, STDERR, "the events API did not answer 200, with its status and body"))
    carries = ListEvents
    source = ("evctl/main.go::list",)


class Send(Command):
    does = "Put one OrderPlaced event about the named order on the company bus, and print the id the bus gave it."
    program = "evctl"
    argv = ("send", Option("--order", "order"))
    args = Object("SendArgs", order=Field(Str(classes={"an order id with a space": "order 1"}), does="the order id the event carries"))
    answers = (Exit(0, Lines(opaque=("sent OrderPlaced on ",)), "the line sent OrderPlaced on the bus, with the event id"),
               Exit(1, STDERR, "the bus refused the event"),
               Exit(2, STDERR, "the usage line, when no order id is given"))
    refusals = Refusals(missing=Refusal("usage: evctl send --order ID", 2))
    carries = SendOrder
    source = ("evctl/main.go::send",)


ALL = (List, Send)
