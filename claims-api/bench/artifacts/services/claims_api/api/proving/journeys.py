from ostler.servicebook import Journey
from services.claims_api.api.answers import NotYourClaim
from services.claims_api.api.decide import DecideClaim, NotedClaimDenied
from services.claims_api.api.reading import GetClaim
from services.claims_api.api.submit import ClaimFiled, SubmitClaim
from services.claims_api.shared.actors import adjuster, holder, neighbour


class DenyWithANote(Journey):
    """An adjuster denies a claim and writes a note beside the decision."""

    starts_empty = True

    def steps(self):
        filed = yield SubmitClaim.by(
            holder,
            expect=ClaimFiled,
            policy_number="POL-7",
            incident_date="2026-03-14",
            amount_cents=125000,
            description="A branch fell on my car.",
        )
        denied = yield DecideClaim.by(
            adjuster, expect=NotedClaimDenied, id=filed.claim["id"], decision="deny", version=1, note="checked"
        )
        assert (denied.claim["status"], denied.claim["version"]) == ("Denied", 2)
        assert denied.claim["decision_note"] == "checked"


class ReadAnotherHoldersClaim(Journey):
    """A holder asks for a claim that another holder filed, and is refused."""

    starts_empty = True

    def steps(self):
        filed = yield SubmitClaim.by(
            holder,
            expect=ClaimFiled,
            policy_number="POL-7",
            incident_date="2026-03-14",
            amount_cents=125000,
            description="A branch fell on my car.",
        )
        refused = yield GetClaim.by(neighbour, expect=NotYourClaim, id=filed.claim["id"])
        assert refused.title == "Not Your Claim"
        assert not hasattr(refused, "claim")
