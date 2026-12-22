from ostler.servicebook import Journey, unique
from services.claims_api.claims.health import GetHealth
from services.claims_api.claims.proving.fixtures import filed_claim
from services.claims_api.claims.reset import ResetClaims
from services.claims_api.claims.shared.auth import Forbidden, Unauthorized
from services.claims_api.claims.submit import Duplicate, Refused, SubmitClaim
from services.claims_api.shared.actors import adjuster, forger, holder, latecomer, neighbour, visitor

HAIL = {"incident_date": "2026-03-14", "amount_cents": 42000, "description": "Hail broke a skylight."}


class AHolderFilesAClaim(Journey):
    """A holder files a claim and gets it back as the desk recorded it."""

    def steps(self):
        assert (yield GetHealth.by(visitor)).status == "ok"
        made = yield SubmitClaim.by(holder, policy_number=unique("POL-{}"), **HAIL)
        assert made.claim.policy_number.startswith("POL-")
        assert made.claim.amount_cents == 42000
        assert (made.claim.status, made.claim.version) == ("Submitted", 1)


class AClaimIsFiledOnce(Journey):
    """A second claim for the same policy and date is refused, and another holder's is not."""

    def steps(self):
        first = yield filed_claim()
        yield SubmitClaim.by(holder, policy_number=first.policy_number, **HAIL, expect=Duplicate)
        theirs = yield SubmitClaim.by(neighbour, policy_number=first.policy_number, **HAIL)
        assert theirs.claim.id != first.id
        yield filed_claim(policy=first.policy_number, day="2026-03-20")


class OnlyAKnownCallerFiles(Journey):
    """Nobody files a claim without a token the sign-in service stands behind today."""

    def steps(self):
        silent = yield SubmitClaim.by(visitor, policy_number=unique("POL-{}"), **HAIL, expect=Unauthorized)
        assert silent.detail == "The request carried no bearer token."
        for caller in (latecomer, forger):
            turned_away = yield SubmitClaim.by(caller, policy_number=unique("POL-{}"), **HAIL, expect=Unauthorized)
            assert turned_away.detail == "The bearer token was not accepted."
        yield SubmitClaim.by(holder, policy_number=unique("POL-{}"), **HAIL)


class ADateIsACalendarDate(Journey):
    """A date written another way is refused, and the claim goes through once it is corrected."""

    def steps(self):
        told = yield SubmitClaim.by(
            holder, policy_number=unique("POL-{}"), incident_date="14 March", amount_cents=1, description="Hail.", expect=Refused
        )
        assert list(told.errors) == ["incident_date"]
        yield SubmitClaim.by(holder, policy_number=unique("POL-{}"), **HAIL)


class OnlyTheDeskEmptiesTheLedger(Journey):
    """A holder cannot throw claims away. An adjuster can, and the policy can be claimed on again."""

    def steps(self):
        kept = yield filed_claim()
        yield ResetClaims.by(neighbour, expect=Forbidden)
        yield SubmitClaim.by(holder, policy_number=kept.policy_number, **HAIL, expect=Duplicate)
        yield ResetClaims.by(adjuster)
        yield filed_claim(policy=kept.policy_number)
