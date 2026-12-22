from __future__ import annotations

from typing import Literal, assert_never

from ostler.servicebook import Action, Condition, Gives, OneOf
from services.claims_api.shared.actors import forger, holder, lapsed


class SignedIn(Gives):
    pass


class NoToken(Gives):
    pass


class BadToken(Gives):
    pass


class CheckCaller(Action):
    """Reads who is calling from the bearer token, and turns away one that is forged or past its expiry."""

    type Outcome = SignedIn | NoToken | BadToken
    token: Literal["a bearer token", "missing"] = OneOf(
        "a bearer token",
        "missing",
        alone="the caller sends it",
        code=("app/api/authz.go::bearerToken", "app/api/openapi.yml"),
    )
    trust: Literal["good", "not a proof", "past its expiry"] = Condition(
        {"good": holder, "not a proof": forger, "past its expiry": lapsed},
        code=("app/api/authz.go::Require", "app/api/main.go::main"),
    )
    source = "app/api/authz.go::Require"

    def result(self) -> CheckCaller.Outcome:
        match self.token:
            case "missing":
                return NoToken()
            case "a bearer token":
                pass
            case _:
                assert_never(self.token)
        match self.trust:
            case "not a proof" | "past its expiry":
                return BadToken()
            case "good":
                return SignedIn()
            case _:
                assert_never(self.trust)
