from __future__ import annotations

from ostler.book import STDERR, Command, Exit, Refusal, Refusals

from .action import StartApi


class Serve(Command):
    does = ("Start the events API, which runs until it is stopped. It takes no argument. EVENTS_TABLE names the store and "
            "AUTH0_DOMAIN the sign-in service, and neither has a default. PORT is the port it listens on, 8080 by default. "
            "JWKS_CACHE_TTL is how long it keeps the sign-in service's keys, 10m by default. LD_SDK_KEY is the key of the "
            "flag service, and LD_BASE_URI its address when it is not the vendor's.")
    program = "viewer"
    argv = ("serve",)
    answers = (Exit(1, STDERR, "a setting is missing or does not read, an argument or a flag is unknown, or the port is taken"),)
    refusals = Refusals(unknown_flag=Refusal("Error: unknown flag: --a-flag-no-command-has", 1))
    carries = StartApi
    source = ("viewer/serve.go::serveCommand", "viewer/serve.go::serve", "viewer/main.go::requireEnv", "viewer/main.go::envOr")
