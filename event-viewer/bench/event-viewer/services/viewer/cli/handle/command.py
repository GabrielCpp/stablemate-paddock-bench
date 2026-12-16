from __future__ import annotations

from ostler.book import STDERR, Command, Exit, Refusal, Refusals

from .action import StartHandler


class Handle(Command):
    does = ("Start the queue handler, which stores each bus event and runs until it is stopped. It takes no argument. "
            "EVENTS_TABLE names the store and EVENTS_QUEUE_URL the queue, and neither has a default.")
    program = "viewer"
    argv = ("handle",)
    answers = (Exit(1, STDERR, "a setting is missing, an argument or a flag is unknown, or the AWS configuration could not be loaded"),)
    refusals = Refusals(unknown_flag=Refusal("Error: unknown flag: --a-flag-no-command-has", 1))
    carries = StartHandler
    source = ("viewer/handle.go::handleCommand", "viewer/handle.go::handle", "viewer/main.go::requireEnv")
