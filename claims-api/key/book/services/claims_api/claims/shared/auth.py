from typing import Literal

from ostler.servicebook import Action, Answer, Condition, Gives, OneOf
from services.claims_api.shared.actors import forger, holder, latecomer


class KnownCaller(Gives):
    """Somebody the sign-in service vouches for."""


class NotAnAdjuster(Gives):
    """Somebody the sign-in service vouches for, who may not act for the desk."""


class NoToken(Gives):
    """A caller who sent no bearer token."""


class TokenRefused(Gives):
    """A caller whose token is forged, or ran out."""


type Caller = KnownCaller | NoToken | TokenRefused


class CheckCaller(Action):
    """Says who is asking, from the token the request carries."""

    token: Literal["a token", "missing"] = OneOf(
        "a token", "missing", alone="the caller sends it", code="app/api/authz.go::bearerToken"
    )
    trust: Literal["good", "ran out", "forged"] = Condition(
        {"good": holder, "ran out": latecomer, "forged": forger}, code="app/api/authz.go::Auth.Require"
    )
    source = "app/api/authz.go::Auth.Require"

    def result(self) -> Caller:
        if self.token == "missing":
            return NoToken()
        if self.trust != "good":
            return TokenRefused()
        return KnownCaller()


class Unauthorized(Answer, code=401):
    title: str = "Unauthorized"
    detail: str = ""


class Forbidden(Answer, code=403):
    title: str = "Adjusters Only"
    detail: str = ""


class LedgerUnavailable(Answer, code=500):
    title: str = "Ledger Unavailable"


class LedgerFailed(Gives):
    """The file the claims are kept in cannot be read or written."""


def unauthorized(caller: NoToken | TokenRefused) -> Unauthorized:
    if isinstance(caller, NoToken):
        return Unauthorized(detail="The request carried no bearer token.")
    return Unauthorized(detail="The bearer token was not accepted.")
