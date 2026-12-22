from __future__ import annotations

from typing import Literal, assert_never

from ostler.servicebook import Action, Condition, Gives, OneOf
from services.third_party.company_sign_in.actors import customer, forger


class SignedIn(Gives):
    pass


class NoToken(Gives):
    pass


class BadToken(Gives):
    pass


class CheckCaller(Action):
    """Reads who is calling from the bearer token, and turns away one that the company's sign-in never made."""

    type Outcome = SignedIn | NoToken | BadToken
    token: Literal["a bearer token", "missing"] = OneOf(
        "a bearer token", "missing", alone="the caller sends it", code="internal/auth/verifier.go::BearerToken")
    trust: Literal["good", "not a proof"] = Condition(
        {"good": customer, "not a proof": forger}, code="internal/auth/verifier.go::Verify")
    source = "internal/auth/interceptor.go::authenticate"

    def result(self) -> CheckCaller.Outcome:
        match self.token:
            case "missing":
                return NoToken()
            case "a bearer token":
                pass
            case _:
                assert_never(self.token)
        match self.trust:
            case "not a proof":
                return BadToken()
            case "good":
                return SignedIn()
            case _:
                assert_never(self.trust)
