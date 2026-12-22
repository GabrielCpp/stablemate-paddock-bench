from ostler.servicebook import Journey, Promise, restart
from services.claims_api.claims.decide import DecideClaim, Stale
from services.claims_api.claims.proving.fixtures import filed_claim
from services.claims_api.claims.read import GetClaim, NotFound
from services.claims_api.claims.shared.auth import Forbidden, Unauthorized
from services.claims_api.shared.actors import adjuster, forger, holder, latecomer, visitor


class AnAdjusterDecides(Journey):
    """An adjuster approves one claim and denies another, and the holder reads both answers."""

    def steps(self):
        for word, status in (("approve", "Approved"), ("deny", "Denied")):
            claim = yield filed_claim()
            told = yield DecideClaim.by(adjuster, id=claim.id, decision=word, version=claim.version, note="Photos agree.")
            assert (told.claim.status, told.claim.version) == (status, claim.version + 1)
            read = yield GetClaim.by(holder, id=claim.id)
            assert (read.claim.status, read.claim.decision_note) == (status, "Photos agree.")


class ADecisionNamesTheVersionItRead(Journey):
    """Two adjusters read the same claim, and the second to decide is told it moved."""

    def steps(self):
        claim = yield filed_claim()
        yield DecideClaim.by(adjuster, id=claim.id, decision="approve", version=claim.version)
        yield DecideClaim.by(adjuster, id=claim.id, decision="deny", version=claim.version, expect=Stale)
        assert (yield GetClaim.by(holder, id=claim.id)).claim.status == "Approved"


class OnlyAnAdjusterDecides(Journey):
    """A holder learns nothing about a claim by trying to decide it."""

    def steps(self):
        claim = yield filed_claim()
        yield DecideClaim.by(holder, id=claim.id, decision="approve", version=claim.version, expect=Forbidden)
        yield DecideClaim.by(holder, id=claim.id, decision="approve", version=claim.version + 5, expect=Forbidden)
        yield DecideClaim.by(holder, id="cl-0", decision="approve", version=1, expect=Forbidden)
        yield DecideClaim.by(adjuster, id="cl-0", decision="approve", version=1, expect=NotFound)
        for caller in (visitor, latecomer, forger):
            yield DecideClaim.by(caller, id=claim.id, decision="approve", version=claim.version, expect=Unauthorized)
        assert (yield GetClaim.by(holder, id=claim.id)).claim.status == "Submitted"


class ADecisionSurvivesARestart(Promise):
    """A decision is still on the claim after the service restarts."""

    kind = "lasting"

    def steps(self):
        claim = yield filed_claim()
        yield DecideClaim.by(adjuster, id=claim.id, decision="deny", version=claim.version)
        yield restart("api")
        read = yield GetClaim.by(holder, id=claim.id)
        assert (read.claim.status, read.claim.version) == ("Denied", claim.version + 1)
