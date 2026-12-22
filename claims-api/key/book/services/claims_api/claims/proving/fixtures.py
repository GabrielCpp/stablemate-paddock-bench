from ostler.servicebook import fixture, unique
from services.claims_api.claims.model.claims import Claim
from services.claims_api.claims.submit import SubmitClaim
from services.claims_api.shared.actors import holder, neighbour


@fixture(Claim)
def filed_claim(policy: str = unique("POL-{}"), day: str = "2026-03-14"):
    """A claim the holder filed."""
    made = yield SubmitClaim.by(
        holder, policy_number=policy, incident_date=day, amount_cents=42000, description="Hail broke a skylight."
    )
    return made.claim


@fixture(Claim)
def neighbours_claim(policy: str = unique("POL-{}"), day: str = "2026-03-15"):
    """A claim the neighbour filed."""
    made = yield SubmitClaim.by(
        neighbour, policy_number=policy, incident_date=day, amount_cents=9900, description="A fence came down."
    )
    return made.claim
