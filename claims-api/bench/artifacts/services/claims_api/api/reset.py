from __future__ import annotations

from typing import Literal, assert_never

from ostler.servicebook import Action, Answer, Condition, Endpoint, From, Gives, Writes
from services.claims_api.api.answers import AdjustersEmpty, NoBearerToken, TokenNotAccepted
from services.claims_api.api.caller import BadToken, CheckCaller, NoToken, SignedIn
from services.claims_api.api.model.claim import StoredClaims
from services.claims_api.shared.actors import adjuster, colleague, holder


class NotTheirJob(Gives):
    pass


class Wiped(Gives):
    pass


class EmptyLedger(Action):
    """Drops every claim and starts the numbering again, for an adjuster."""

    type Outcome = NotTheirJob | Wiped
    role: Literal["adjuster", "holder"] = Condition(
        {"adjuster": adjuster, "holder": holder},
        code="app/api/authz.go::IsAdjuster",
    )
    stored: StoredClaims.Value = From(StoredClaims, code="app/api/store.go::Write")
    source = "app/api/reset.go::ResetClaims"

    def result(self) -> EmptyLedger.Outcome:
        if self.role != "adjuster":
            return NotTheirJob()
        match self.stored:
            case StoredClaims.Value.ABSENT | StoredClaims.Value.KEPT:
                return Wiped(), Writes(StoredClaims, StoredClaims.Value.ABSENT)
            case _:
                assert_never(self.stored)


class LedgerEmptied(Answer, code=204):
    pass


class ResetClaims(Endpoint, by=(adjuster, colleague)):
    """Empties the ledger."""

    type Outcome = LedgerEmptied | AdjustersEmpty | NoBearerToken | TokenNotAccepted
    route = "DELETE /api/claims"
    headers = {"Authorization": CheckCaller.token}
    caller: CheckCaller.Outcome = From(CheckCaller)
    emptied: EmptyLedger.Outcome = From(EmptyLedger)
    source = "app/api/reset.go::ResetClaims"

    def result(self) -> ResetClaims.Outcome:
        match self.caller:
            case NoToken():
                return NoBearerToken()
            case BadToken():
                return TokenNotAccepted()
            case SignedIn():
                pass
            case _:
                assert_never(self.caller)
        match self.emptied:
            case NotTheirJob():
                return AdjustersEmpty()
            case Wiped():
                return LedgerEmptied()
            case _:
                assert_never(self.emptied)
