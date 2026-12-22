from ostler.servicebook import fixture, unique
from services.claims_api.api.model.claim import Claim, DecisionNote
from services.claims_api.shared.actors import adjuster, holder


@fixture(Claim)
def a_filed_claim():
    """The only claim on file, filed by the holder for the policy and day the next request names."""
    from services.claims_api.api.reset import ResetClaims
    from services.claims_api.api.submit import ClaimFiled, SubmitClaim

    yield ResetClaims.by(adjuster)
    filed = yield SubmitClaim.by(
        holder,
        expect=ClaimFiled,
        policy_number="POL-100",
        incident_date="2026-03-16",
        amount_cents=125000,
        description="Water damage in the kitchen.",
    )
    return filed


@fixture(Claim)
def a_decided_claim():
    """A claim an adjuster already decided, so the version its filing gave is no longer the one on file."""
    from services.claims_api.api.decide import ClaimApproved, DecideClaim
    from services.claims_api.api.submit import ClaimFiled, SubmitClaim

    filed = yield SubmitClaim.by(
        holder,
        expect=ClaimFiled,
        policy_number=unique("POL-{}"),
        incident_date="2026-03-16",
        amount_cents=125000,
        description="Water damage in the kitchen.",
    )
    yield DecideClaim.by(
        adjuster, expect=ClaimApproved, id=filed.claim["id"], decision="approve", version=1, note=None
    )
    return filed


@fixture(DecisionNote)
def a_noted_claim():
    """A claim an adjuster decided and wrote a note on."""
    from services.claims_api.api.decide import DecideClaim, NotedClaimApproved
    from services.claims_api.api.submit import ClaimFiled, SubmitClaim

    filed = yield SubmitClaim.by(
        holder,
        expect=ClaimFiled,
        policy_number=unique("POL-{}"),
        incident_date="2026-03-16",
        amount_cents=125000,
        description="Water damage in the kitchen.",
    )
    decided = yield DecideClaim.by(
        adjuster,
        expect=NotedClaimApproved,
        id=filed.claim["id"],
        decision="approve",
        version=1,
        note="checked",
    )
    return decided
