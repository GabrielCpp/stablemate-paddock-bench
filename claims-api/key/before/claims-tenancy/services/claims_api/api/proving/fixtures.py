from ostler.servicebook import fixture
from services.claims_api.api.model.claim import Claim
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
