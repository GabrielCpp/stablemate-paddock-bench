from __future__ import annotations

from typing import assert_never

from ostler.servicebook import Action, Answer, Endpoint, From, Gives, Opaque
from services.claims_api.api.answers import NoBearerToken, TokenNotAccepted
from services.claims_api.api.caller import BadToken, CheckCaller, NoToken, SignedIn
from services.claims_api.api.model.claim import StoredClaims
from services.claims_api.shared.actors import adjuster, colleague, holder, neighbour


class NothingOnFile(Gives):
    pass


class SomeOnFile(Gives):
    pass


class VisibleClaims(Action):
    """Picks what a caller sees: every claim for an adjuster, and for a holder the claims they filed."""

    type Outcome = NothingOnFile | SomeOnFile
    stored: StoredClaims.Value = From(StoredClaims, code="app/api/list.go::ListClaims")
    source = "app/api/scope.go::VisibleTo"

    def result(self) -> VisibleClaims.Outcome:
        match self.stored:
            case StoredClaims.Value.ABSENT:
                return NothingOnFile()
            case StoredClaims.Value.KEPT:
                return SomeOnFile()
            case _:
                assert_never(self.stored)


class NoClaims(Answer, code=200, shape={"claims": []}):
    pass


class ClaimsListed(Answer, code=200):
    claims: list = Opaque(list, why="each claim the caller may see, in the order they were filed")


class ListClaims(Endpoint, by=(holder, neighbour, adjuster, colleague)):
    """Lists the claims the caller may see."""

    type Outcome = NoClaims | ClaimsListed | NoBearerToken | TokenNotAccepted
    route = "GET /api/claims"
    headers = {"Authorization": CheckCaller.token}
    caller: CheckCaller.Outcome = From(CheckCaller)
    visible: VisibleClaims.Outcome = From(VisibleClaims)
    source = "app/api/list.go::ListClaims"

    def result(self) -> ListClaims.Outcome:
        match self.caller:
            case NoToken():
                return NoBearerToken()
            case BadToken():
                return TokenNotAccepted()
            case SignedIn():
                pass
            case _:
                assert_never(self.caller)
        match self.visible:
            case NothingOnFile():
                return NoClaims()
            case SomeOnFile():
                return ClaimsListed()
            case _:
                assert_never(self.visible)
