from __future__ import annotations

from typing import Literal, assert_never

from ostler.servicebook import Action, Answer, Condition, Endpoint, Field, From, Gives, OneOf, Writes
from services.claims_api.api.answers import (
    NOTED_CLAIM,
    AdjustersDecide,
    FieldsRefused,
    MalformedBody,
    NoBearerToken,
    NoSuchClaim,
    StaleDecision,
    TokenNotAccepted,
)
from services.claims_api.api.caller import BadToken, CheckCaller, NoToken, SignedIn
from services.claims_api.api.finding import FindClaim, NotOnFile, OnFile
from services.claims_api.api.model.claim import Claim, StoredClaims
from services.claims_api.api.proving.fixtures import a_decided_claim
from services.claims_api.shared.actors import adjuster, colleague, holder


class NotTheirJob(Gives):
    pass


class Unreadable(Gives):
    pass


class Refused(Gives):
    pass


class ChangedSince(Gives):
    pass


class Decided(Gives):
    approved: bool
    noted: bool


class RecordDecision(Action):
    """Approves or denies a claim for an adjuster who quotes the version on file."""

    type Outcome = NotTheirJob | Unreadable | Refused | NotOnFile | ChangedSince | Decided
    role: Literal["adjuster", "holder"] = Condition(
        {"adjuster": adjuster, "holder": holder},
        code="app/api/authz.go::IsAdjuster",
    )
    decision: Literal["approve", "deny", "missing", "defer"] = OneOf(
        "approve", "deny", "missing", "defer", alone="the caller sends it", code="app/api/decide.go::DecideClaim"
    )
    version: Literal["given", "missing", "not a number", "below 1"] = Field(
        int, least=1, example=1, code="app/api/decide.go::DecideClaim"
    )
    note: Literal["checked", "missing", "empty"] = OneOf(
        "checked", "missing", "empty", alone="the caller sends it", code="app/api/decide.go::DecideClaim"
    )
    read: Literal["the claim as it stands", "the claim before another decision"] = Condition(
        {"the claim as it stands": StoredClaims, "the claim before another decision": a_decided_claim},
        code="app/api/decide.go::DecideClaim",
    )
    claim: FindClaim.Outcome = From(FindClaim)
    source = "app/api/decide.go::DecideClaim"

    def result(self) -> RecordDecision.Outcome:
        if self.role != "adjuster":
            return NotTheirJob()
        if self.version == "not a number":
            return Unreadable()
        if self.decision not in ("approve", "deny") or self.version != "given":
            return Refused()
        match self.claim:
            case NotOnFile():
                return self.claim
            case OnFile(noted=already_noted):
                pass
            case _:
                assert_never(self.claim)
        if self.read == "the claim before another decision":
            return ChangedSince()
        match self.note:
            case "checked":
                noted = True
            case "empty":
                noted = False
            case "missing":
                noted = already_noted
            case _:
                assert_never(self.note)
        return (
            Decided(approved=self.decision == "approve", noted=noted),
            Writes(StoredClaims, StoredClaims.Value.KEPT),
        )


class ClaimApproved(Answer, code=200, shape={"claim": {**Claim.fields(), "status": "Approved"}}):
    pass


class ClaimDenied(Answer, code=200, shape={"claim": {**Claim.fields(), "status": "Denied"}}):
    pass


class NotedClaimApproved(Answer, code=200, shape={"claim": {**NOTED_CLAIM, "status": "Approved"}}):
    pass


class NotedClaimDenied(Answer, code=200, shape={"claim": {**NOTED_CLAIM, "status": "Denied"}}):
    pass


class DecideClaim(Endpoint, by=(adjuster, colleague)):
    """Records an adjuster's decision on a claim, with their note."""

    type Outcome = (
        ClaimApproved
        | ClaimDenied
        | NotedClaimApproved
        | NotedClaimDenied
        | AdjustersDecide
        | FieldsRefused
        | MalformedBody
        | NoSuchClaim
        | StaleDecision
        | NoBearerToken
        | TokenNotAccepted
    )
    route = "POST /api/claims/{id}/decision"
    headers = {"Authorization": CheckCaller.token}
    takes = {
        "id": Claim.id,
        "decision": RecordDecision.decision,
        "version": RecordDecision.version,
        "note": RecordDecision.note,
    }
    caller: CheckCaller.Outcome = From(CheckCaller)
    recorded: RecordDecision.Outcome = From(RecordDecision)
    source = "app/api/decide.go::DecideClaim"

    def result(self) -> DecideClaim.Outcome:
        match self.caller:
            case NoToken():
                return NoBearerToken()
            case BadToken():
                return TokenNotAccepted()
            case SignedIn():
                pass
            case _:
                assert_never(self.caller)
        match self.recorded:
            case NotTheirJob():
                return AdjustersDecide()
            case Unreadable():
                return MalformedBody()
            case Refused():
                return FieldsRefused()
            case NotOnFile():
                return NoSuchClaim()
            case ChangedSince():
                return StaleDecision()
            case Decided(approved=True, noted=True):
                return NotedClaimApproved()
            case Decided(approved=True):
                return ClaimApproved()
            case Decided(noted=True):
                return NotedClaimDenied()
            case Decided():
                return ClaimDenied()
            case _:
                assert_never(self.recorded)
