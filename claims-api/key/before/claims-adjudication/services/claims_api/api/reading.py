from __future__ import annotations

from typing import Literal, assert_never

from ostler.servicebook import Action, Answer, Condition, Endpoint, From, Gives
from services.claims_api.api.answers import NoBearerToken, TokenNotAccepted
from services.claims_api.api.caller import BadToken, CheckCaller, NoToken, SignedIn
from services.claims_api.api.finding import FindClaim, NotOnFile, OnFile
from services.claims_api.api.model.claim import Claim
from services.claims_api.shared.actors import adjuster, colleague, holder, neighbour


class NotYourClaim(
    Answer, code=403, shape={"title": "Not Your Claim", "detail": "The claim is on file and belongs to another holder."}
):
    pass


class NoSuchClaim(Answer, code=404, shape={"title": "No Such Claim"}):
    pass


class NotTheirs(Gives):
    pass


class Shown(Gives):
    pass


class ReadClaim(Action):
    """Looks a claim up by its number, and shows it to the holder who filed it or to an adjuster."""

    type Outcome = NotOnFile | NotTheirs | Shown
    whose: Literal["theirs", "another holder's"] = Condition(
        {"theirs": holder, "another holder's": neighbour}, code="app/api/scope.go::Entitled"
    )
    claim: FindClaim.Outcome = From(FindClaim)
    source = "app/api/get.go::GetClaim"

    def result(self) -> ReadClaim.Outcome:
        match self.claim:
            case NotOnFile():
                return self.claim
            case OnFile():
                pass
            case _:
                assert_never(self.claim)
        match self.whose:
            case "another holder's":
                return NotTheirs()
            case "theirs":
                return Shown()
            case _:
                assert_never(self.whose)


class ClaimShown(Answer, code=200, shape={"claim": Claim.fields()}):
    pass


class GetClaim(Endpoint, by=(holder, adjuster, colleague)):
    """Shows one claim to the person entitled to it."""

    type Outcome = (
        ClaimShown
        | NotYourClaim
        | NoSuchClaim
        | NoBearerToken
        | TokenNotAccepted
    )
    route = "GET /api/claims/{id}"
    headers = {"Authorization": CheckCaller.token}
    takes = {"id": Claim.id}
    caller: CheckCaller.Outcome = From(CheckCaller)
    claim: ReadClaim.Outcome = From(ReadClaim)
    source = "app/api/get.go::GetClaim"

    def result(self) -> GetClaim.Outcome:
        match self.caller:
            case NoToken():
                return NoBearerToken()
            case BadToken():
                return TokenNotAccepted()
            case SignedIn():
                pass
            case _:
                assert_never(self.caller)
        match self.claim:
            case NotOnFile():
                return NoSuchClaim()
            case NotTheirs():
                return NotYourClaim()
            case Shown():
                return ClaimShown()
            case _:
                assert_never(self.claim)
