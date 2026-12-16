"""evctl as a person runs it: the program built from this checkout, typed in a sandbox with Alice's token."""

from __future__ import annotations

from ostler.book import CommandSurface, Environment

from ..shared.cast import ALICE
from ..shared.program import program
from ..shared.sign_in import SignIn


def evctl(environment: Environment) -> CommandSurface:
    sign_in = SignIn(environment)
    return program("evctl", {
        "EVCTL_API_URL": environment.address("viewer"),
        "EVCTL_TOKEN": sign_in.signed_in(ALICE.identity, sign_in.place.alice),
        "AWS_REGION": "us-east-1", "AWS_ACCESS_KEY_ID": "emulator", "AWS_SECRET_ACCESS_KEY": "emulator",
    })
