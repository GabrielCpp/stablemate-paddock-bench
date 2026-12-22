from typing import Literal, assert_never

from ostler.servicebook import Action, Answer, Condition, Endpoint, Field, From, Gives, Listed
from services.claims_api.claims.model.claims import Claim, Claims, LedgerFile
from services.claims_api.claims.shared.auth import (
    Caller,
    CheckCaller,
    KnownCaller,
    NoToken,
    TokenRefused,
    Unauthorized,
    unauthorized,
)
from services.claims_api.shared.actors import adjuster, holder, neighbour


class ClaimsGathered(Gives):
    """The claims the caller may see: their own, or every one for an adjuster."""

    empty: bool = False


type GatherClaimsResult = NoToken | TokenRefused | ClaimsGathered


class GatherClaims(Action):
    """Gathers a holder's own claims, or every claim for an adjuster."""

    caller: Caller = From(CheckCaller)
    held: Claims.Value = From(Claims, code="app/api/scope.go::VisibleTo")
    source = "app/api/list.go::Server.ListClaims"

    def result(self) -> GatherClaimsResult:
        match self.caller:
            case NoToken() | TokenRefused():
                return self.caller
            case KnownCaller():
                return ClaimsGathered(empty=self.held == Claims.Value.ABSENT)
            case _:
                assert_never(self.caller)


class ClaimList(Answer, code=200):
    claims: list[Claim] = Listed(Claim)


class ListClaims(Endpoint):
    """Lists the claims the caller may see."""

    route = "GET /api/claims"
    by = (holder, neighbour, adjuster)
    headers = {"Authorization": CheckCaller.token}
    needs = ((LedgerFile, "read"),)
    gathered: GatherClaimsResult = From(GatherClaims)
    source = "app/api/list.go::Server.ListClaims"

    def result(self) -> ClaimList | Unauthorized:
        match self.gathered:
            case NoToken() | TokenRefused():
                return unauthorized(self.gathered)
            case ClaimsGathered():
                return ClaimList()
            case _:
                assert_never(self.gathered)


class NoSuchClaim(Gives):
    """No claim has this number."""


class SomebodyElses(Gives):
    """The claim belongs to another holder."""


class ClaimFound(Gives):
    """The claim, for somebody who may read it."""


type FetchClaimResult = NoToken | TokenRefused | NoSuchClaim | SomebodyElses | ClaimFound


class FetchClaim(Action):
    """Finds one claim, for its holder or an adjuster."""

    caller: Caller = From(CheckCaller)
    held: Claims.Value = From(Claims, code="app/api/store.go::Store")
    role: Literal["holder", "adjuster"] = Condition(
        {"holder": holder, "adjuster": adjuster}, code="app/api/authz.go::Identity.IsAdjuster"
    )
    filed_by: Literal["the caller", "another holder"] = Condition(
        {"the caller": Claims, "another holder": Claims}, code="app/api/scope.go::Entitled"
    )
    source = "app/api/get.go::Server.GetClaim"

    def result(self) -> FetchClaimResult:
        match self.caller:
            case NoToken() | TokenRefused():
                return self.caller
            case KnownCaller():
                pass
            case _:
                assert_never(self.caller)
        if self.held == Claims.Value.ABSENT:
            return NoSuchClaim()
        if self.role == "holder" and self.filed_by == "another holder":
            return SomebodyElses()
        return ClaimFound()


class ClaimRead(Answer, code=200):
    claim: type[Claim] = Claim


class NotFound(Answer, code=404):
    title: str = "No Such Claim"


class NotYours(Answer, code=403):
    title: str = "Not Your Claim"
    detail: str = "The claim is on file and belongs to another holder."


class GetClaim(Endpoint):
    """Reads one claim."""

    route = "GET /api/claims/{id}"
    by = (holder, neighbour, adjuster)
    headers = {"Authorization": CheckCaller.token}
    takes = {"id": Field(str)}
    needs = ((LedgerFile, "read"),)
    fetched: FetchClaimResult = From(FetchClaim)
    source = "app/api/get.go::Server.GetClaim"

    def result(self) -> ClaimRead | Unauthorized | NotFound | NotYours:
        match self.fetched:
            case NoToken() | TokenRefused():
                return unauthorized(self.fetched)
            case NoSuchClaim():
                return NotFound()
            case SomebodyElses():
                return NotYours()
            case ClaimFound():
                return ClaimRead()
            case _:
                assert_never(self.fetched)
