from ostler.servicebook import Journey
from services.claims_api.claims.proving.fixtures import filed_claim, neighbours_claim
from services.claims_api.claims.read import GetClaim, ListClaims, NotFound, NotYours
from services.claims_api.claims.shared.auth import Unauthorized
from services.claims_api.shared.actors import adjuster, forger, holder, latecomer, neighbour, visitor


class AHolderSeesOnlyTheirOwnClaims(Journey):
    """Two holders share a policy, and each sees the claims they filed and no other."""

    def steps(self):
        mine = yield filed_claim()
        theirs = yield neighbours_claim(policy=mine.policy_number)
        seen = {claim.id for claim in (yield ListClaims.by(holder)).claims}
        assert mine.id in seen
        assert theirs.id not in seen
        across = {claim.id for claim in (yield ListClaims.by(neighbour)).claims}
        assert theirs.id in across
        assert mine.id not in across
        assert {mine.id, theirs.id} <= {claim.id for claim in (yield ListClaims.by(adjuster)).claims}


class AClaimIsReadByItsHolderAndTheDesk(Journey):
    """The holder and an adjuster open a claim, and another holder is told it is not theirs."""

    def steps(self):
        mine = yield filed_claim()
        assert (yield GetClaim.by(holder, id=mine.id)).claim.policy_number == mine.policy_number
        assert (yield GetClaim.by(adjuster, id=mine.id)).claim.id == mine.id
        yield GetClaim.by(neighbour, id=mine.id, expect=NotYours)
        yield GetClaim.by(holder, id="cl-0", expect=NotFound)


class OnlyAKnownCallerReads(Journey):
    """Nobody reads a claim without a token the sign-in service stands behind today."""

    def steps(self):
        mine = yield filed_claim()
        for caller in (visitor, latecomer, forger):
            yield ListClaims.by(caller, expect=Unauthorized)
            yield GetClaim.by(caller, id=mine.id, expect=Unauthorized)
