from typing import Literal, assert_never

from ostler.servicebook import Action, Answer, Condition, Endpoint, Field, From, Gives, Unreachable, Validate, Writes
from services.claims_api.claims.model.claims import Claims, LedgerFile
from services.claims_api.claims.read import ClaimRead, NoSuchClaim, NotFound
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
from services.claims_api.claims.submit import Malformed, NotJson, Refused
from services.claims_api.shared.actors import adjuster, holder

DECIDE = "app/api/decide.go::Server.DecideClaim"
VERDICT = Field(str, one_of=("approve", "deny"))
VERSION = Field(int, least=1)
NOTE = Field(str, required=False)


class NoDecision(Gives):
    """The adjuster neither approved nor denied."""


class NoVersion(Gives):
    """The adjuster did not say which version of the claim they read."""


class ClaimMoved(Gives):
    """Somebody decided the claim since the adjuster read it."""


class ClaimDecided(Gives):
    """The decision is on the claim."""


type RecordDecisionResult = (
    NoToken | TokenRefused | NotAnAdjuster | NotJson | NoDecision | NoVersion | NoSuchClaim | ClaimMoved | LedgerFailed | ClaimDecided
)


class RecordDecision(Action):
    """Records an adjuster's decision on the version of the claim they read."""

    caller: Caller = From(CheckCaller)
    role: Literal["adjuster", "holder"] = Condition(
        {"adjuster": adjuster, "holder": holder}, code="app/api/authz.go::Identity.IsAdjuster"
    )
    checked = Validate(
        {"decision": VERDICT, "version": VERSION},
        refused=NoVersion(),
        by_field={"decision": NoDecision()},
        by_kind={"type": NotJson()},
        code=DECIDE,
    )
    held: Claims.Value | Unreachable = From(Claims, Unreachable, code="app/api/store.go::Store")
    since_read: Literal["unchanged", "decided by another"] = Condition(
        {"unchanged": Claims, "decided by another": Claims}, code=DECIDE
    )
    source = DECIDE

    def result(self) -> RecordDecisionResult | tuple[ClaimDecided, Writes]:
        match self.caller:
            case NoToken() | TokenRefused():
                return self.caller
            case KnownCaller():
                pass
            case _:
                assert_never(self.caller)
        if self.role == "holder":
            return NotAnAdjuster()
        match self.held:
            case Unreachable():
                return LedgerFailed()
            case Claims.Value.ABSENT:
                return NoSuchClaim()
            case Claims.Value.SUBMITTED | Claims.Value.DECIDED:
                if self.since_read == "decided by another":
                    return ClaimMoved()
                return ClaimDecided(), Writes(Claims, Claims.Value.DECIDED)
            case _:
                assert_never(self.held)


class Stale(Answer, code=409):
    title: str = "Stale Decision"
    detail: str = "The claim has changed since it was read. Re-read it and decide again."


class DecideClaim(Endpoint):
    """Approves or denies a claim."""

    route = "POST /api/claims/{id}/decision"
    by = adjuster
    headers = {"Authorization": CheckCaller.token}
    takes = {
        "id": Field(str),
        "decision": VERDICT,
        "version": VERSION,
        "note": NOTE,
    }
    needs = ((LedgerFile, "read", "write"),)
    decided: RecordDecisionResult = From(RecordDecision)
    source = DECIDE

    def result(self) -> ClaimRead | Unauthorized | Forbidden | Malformed | Refused | NotFound | Stale | LedgerUnavailable:
        match self.decided:
            case NoToken() | TokenRefused():
                return unauthorized(self.decided)
            case NotAnAdjuster():
                return Forbidden(detail="Deciding a claim is an adjuster action.")
            case NotJson():
                return Malformed()
            case NoDecision():
                return Refused(errors={"decision": "The decision must be `approve` or `deny`."})
            case NoVersion():
                return Refused(errors={"version": "The claim's current version must be quoted."})
            case NoSuchClaim():
                return NotFound()
            case ClaimMoved():
                return Stale()
            case LedgerFailed():
                return LedgerUnavailable()
            case ClaimDecided():
                return ClaimRead()
            case _:
                assert_never(self.decided)
