from typing import Literal, assert_never

from ostler.servicebook import Action, Answer, Condition, Endpoint, From, Gives, Unreachable, Validate, Writes
from services.claims_api.claims.model.claims import Claim, Claims, LedgerFile
from services.claims_api.claims.shared.auth import (
    Caller,
    CheckCaller,
    KnownCaller,
    LedgerFailed,
    LedgerUnavailable,
    NoToken,
    TokenRefused,
    Unauthorized,
    unauthorized,
)
from services.claims_api.shared.actors import holder

SUBMIT = "app/api/submit.go::Server.SubmitClaim"
CHECKS = "app/api/submit.go::validateSubmission"


class NotJson(Gives):
    """What was sent cannot be read as a claim."""


class NoPolicyNumber(Gives):
    """The claim names no policy."""


class NoIncidentDate(Gives):
    """The claim gives no calendar date."""


class NoAmount(Gives):
    """The claim asks for nothing."""


class NoDescription(Gives):
    """The claim does not say what happened."""


class AlreadyFiled(Gives):
    """The holder already claimed on this policy for this date."""


class ClaimFiled(Gives):
    """The claim is on the books."""


type FileClaimResult = (
    NoToken | TokenRefused | NotJson | NoPolicyNumber | NoIncidentDate | NoAmount | NoDescription | AlreadyFiled | LedgerFailed | ClaimFiled
)


class FileClaim(Action):
    """Puts a holder's claim on the books, once for a policy and a date."""

    caller: Caller = From(CheckCaller)
    checked = Validate(
        {
            "policy_number": Claim.policy_number,
            "incident_date": Claim.incident_date,
            "amount_cents": Claim.amount_cents,
            "description": Claim.description,
        },
        refused=NoAmount(),
        by_field={"policy_number": NoPolicyNumber(), "incident_date": NoIncidentDate(), "description": NoDescription()},
        by_kind={"type": NotJson()},
        code=CHECKS,
    )
    earlier: Literal["none", "one for this policy and date"] = Condition(
        {"none": Claims, "one for this policy and date": Claims}, code="app/api/submit.go::Server.SubmitClaim"
    )
    day: Literal["a calendar date", "written another way"] = Condition(
        {"a calendar date": Claims, "written another way": Claims}, code=CHECKS
    )
    ledger: Claims.Value | Unreachable = From(Claims, Unreachable, code="app/api/store.go::Store")
    source = SUBMIT

    def result(self) -> FileClaimResult | tuple[ClaimFiled, Writes]:
        match self.caller:
            case NoToken() | TokenRefused():
                return self.caller
            case KnownCaller():
                pass
            case _:
                assert_never(self.caller)
        if self.day == "written another way":
            return NoIncidentDate()
        if self.earlier == "one for this policy and date":
            return AlreadyFiled()
        match self.ledger:
            case Unreachable():
                return LedgerFailed()
            case Claims.Value.ABSENT | Claims.Value.SUBMITTED | Claims.Value.DECIDED:
                return ClaimFiled(), Writes(Claims, Claims.Value.SUBMITTED)
            case _:
                assert_never(self.ledger)


class ClaimReply(Answer, code=201):
    claim: type[Claim] = Claim


class Malformed(Answer, code=400):
    title: str = "Malformed Request"
    detail: str = "The body was not a JSON object."


class Refused(Answer, code=422):
    errors: dict[str, str] = {}


class Duplicate(Answer, code=409):
    title: str = "Duplicate Claim"
    detail: str = "A claim for this policy and incident date is already on file."


class SubmitClaim(Endpoint):
    """Files a claim against the caller's own policy."""

    route = "POST /api/claims"
    by = holder
    headers = {"Authorization": CheckCaller.token}
    takes = {
        "policy_number": Claim.policy_number,
        "incident_date": Claim.incident_date,
        "amount_cents": Claim.amount_cents,
        "description": Claim.description,
    }
    needs = ((LedgerFile, "read", "write"),)
    filed: FileClaimResult = From(FileClaim)
    source = SUBMIT

    def result(self) -> ClaimReply | Unauthorized | Malformed | Refused | Duplicate | LedgerUnavailable:
        match self.filed:
            case NoToken() | TokenRefused():
                return unauthorized(self.filed)
            case NotJson():
                return Malformed()
            case NoPolicyNumber():
                return Refused(errors={"policy_number": "A policy number is required."})
            case NoIncidentDate():
                return Refused(errors={"incident_date": "The incident date must be a calendar date, as YYYY-MM-DD."})
            case NoAmount():
                return Refused(errors={"amount_cents": "The claimed amount must be a positive number of cents."})
            case NoDescription():
                return Refused(errors={"description": "A description of the incident is required."})
            case AlreadyFiled():
                return Duplicate()
            case LedgerFailed():
                return LedgerUnavailable()
            case ClaimFiled():
                return ClaimReply()
            case _:
                assert_never(self.filed)
