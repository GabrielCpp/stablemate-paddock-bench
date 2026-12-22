from __future__ import annotations

from typing import Literal, assert_never

from ostler.servicebook import Action, Answer, Condition, Endpoint, Field, From, Gives, OneOf, Writes
from services.claims_api.api.answers import (
    DuplicateClaim,
    FieldsRefused,
    MalformedBody,
    NoBearerToken,
    TokenNotAccepted,
)
from services.claims_api.api.caller import BadToken, CheckCaller, NoToken, SignedIn
from services.claims_api.api.model.claim import Claim, StoredClaims
from services.claims_api.api.proving.fixtures import a_filed_claim
from services.claims_api.shared.actors import adjuster, colleague, holder, neighbour


class Unreadable(Gives):
    pass


class Refused(Gives):
    pass


class FiledNew(Gives):
    pass


class AlreadyFiled(Gives):
    pass


class FileClaim(Action):
    """Files a claim for the caller, and refuses a second one for the same policy and day."""

    type Outcome = Unreadable | Refused | FiledNew | AlreadyFiled
    policy_number: Literal["given", "missing", "empty"] = Field(
        str, least=1, example="POL-100", code="app/api/submit.go::validateSubmission"
    )
    incident_date: Literal["2026-03-16", "14/03/2026"] = OneOf(
        "2026-03-16", "14/03/2026", alone="the caller sends it", code="app/api/submit.go::validateSubmission"
    )
    amount_cents: Literal["given", "missing", "not a number", "below 1"] = Field(
        int, least=1, example=125000, code="app/api/submit.go::validateSubmission"
    )
    description: Literal["given", "missing", "empty"] = Field(
        str, least=1, example="Water damage in the kitchen.", code="app/api/submit.go::validateSubmission"
    )
    prior: Literal["nothing", "a claim for the same day"] = Condition(
        {
            "nothing": StoredClaims,
            "a claim for the same day": a_filed_claim,
        },
        code="app/api/submit.go::SubmitClaim",
    )
    source = "app/api/submit.go::SubmitClaim"

    def result(self) -> FileClaim.Outcome:
        if self.amount_cents == "not a number":
            return Unreadable()
        if (
            self.policy_number != "given"
            or self.incident_date != "2026-03-16"
            or self.amount_cents != "given"
            or self.description != "given"
        ):
            return Refused()
        match self.prior:
            case "nothing":
                return FiledNew(), Writes(StoredClaims, StoredClaims.Value.KEPT)
            case "a claim for the same day":
                return AlreadyFiled()
            case _:
                assert_never(self.prior)


class ClaimFiled(Answer, code=201, shape={"claim": {**Claim.fields(), "status": "Submitted", "version": 1}}):
    pass


class SubmitClaim(Endpoint, by=(holder, neighbour, adjuster, colleague)):
    """Takes a claim from whoever is signed in and answers it with its number."""

    type Outcome = (
        ClaimFiled
        | DuplicateClaim
        | FieldsRefused
        | MalformedBody
        | NoBearerToken
        | TokenNotAccepted
    )
    route = "POST /api/claims"
    headers = {"Authorization": CheckCaller.token}
    takes = {
        "policy_number": FileClaim.policy_number,
        "incident_date": FileClaim.incident_date,
        "amount_cents": FileClaim.amount_cents,
        "description": FileClaim.description,
    }
    caller: CheckCaller.Outcome = From(CheckCaller)
    filing: FileClaim.Outcome = From(FileClaim)
    source = "app/api/submit.go::SubmitClaim"

    def result(self) -> SubmitClaim.Outcome:
        match self.caller:
            case NoToken():
                return NoBearerToken()
            case BadToken():
                return TokenNotAccepted()
            case SignedIn():
                pass
            case _:
                assert_never(self.caller)
        match self.filing:
            case Unreadable():
                return MalformedBody()
            case Refused():
                return FieldsRefused()
            case FiledNew():
                return ClaimFiled()
            case AlreadyFiled():
                return DuplicateClaim()
            case _:
                assert_never(self.filing)
