from typing import Literal, assert_never

from ostler.servicebook import Action, Answer, Condition, Endpoint, From, Gives, Unreachable, Writes
from services.claims_api.claims.model.claims import Claims, LedgerFile
from services.claims_api.claims.shared.auth import (
    Caller,
    CheckCaller,
    Forbidden,
    KnownCaller,
    LedgerFailed,
    LedgerUnavailable,
    NoToken,
    NotAnAdjuster,
    TokenRefused,
    Unauthorized,
    unauthorized,
)
from services.claims_api.shared.actors import adjuster, holder


class LedgerEmptied(Gives):
    """No claim is left."""


type EmptyLedgerResult = NoToken | TokenRefused | NotAnAdjuster | LedgerFailed | LedgerEmptied


class EmptyLedger(Action):
    """Throws away every claim, for an adjuster."""

    caller: Caller = From(CheckCaller)
    role: Literal["adjuster", "holder"] = Condition(
        {"adjuster": adjuster, "holder": holder}, code="app/api/authz.go::Identity.IsAdjuster"
    )
    ledger: Claims.Value | Unreachable = From(Claims, Unreachable, code="app/api/store.go::Store")
    source = "app/api/reset.go::Server.ResetClaims"

    def result(self) -> EmptyLedgerResult | tuple[LedgerEmptied, Writes]:
        match self.caller:
            case NoToken() | TokenRefused():
                return self.caller
            case KnownCaller():
                pass
            case _:
                assert_never(self.caller)
        if self.role == "holder":
            return NotAnAdjuster()
        match self.ledger:
            case Unreachable():
                return LedgerFailed()
            case Claims.Value.ABSENT | Claims.Value.SUBMITTED | Claims.Value.DECIDED:
                return LedgerEmptied(), Writes(Claims, Claims.Value.ABSENT)
            case _:
                assert_never(self.ledger)


class Emptied(Answer, code=204):
    pass


class ResetClaims(Endpoint):
    """Empties the ledger."""

    route = "DELETE /api/claims"
    by = adjuster
    headers = {"Authorization": CheckCaller.token}
    needs = ((LedgerFile, "write"),)
    emptied: EmptyLedgerResult = From(EmptyLedger)
    source = "app/api/reset.go::Server.ResetClaims"

    def result(self) -> Emptied | Unauthorized | Forbidden | LedgerUnavailable:
        match self.emptied:
            case NoToken() | TokenRefused():
                return unauthorized(self.emptied)
            case NotAnAdjuster():
                return Forbidden(detail="Emptying the ledger is an adjuster action.")
            case LedgerFailed():
                return LedgerUnavailable()
            case LedgerEmptied():
                return Emptied()
            case _:
                assert_never(self.emptied)
