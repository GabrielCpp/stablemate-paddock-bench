"""The use cases of the manuals, played."""

from ostler.servicebook import Journey, restart, step
from services.claims_api.api.answers import (
    AdjustersDecide,
    DuplicateClaim,
    FieldsRefused,
    NoBearerToken,
    NotYourClaim,
    StaleDecision,
    TokenNotAccepted,
)
from services.claims_api.api.decide import ClaimApproved, ClaimDenied, DecideClaim, NotedClaimApproved
from services.claims_api.api.health import GetHealth
from services.claims_api.api.listing import ClaimsListed, ListClaims, NoClaims
from services.claims_api.api.reading import ClaimShown, GetClaim, NotedClaimShown
from services.claims_api.api.submit import ClaimFiled, SubmitClaim
from services.claims_api.shared.actors import adjuster, colleague, holder, lapsed, neighbour

BRANCH = {
    "policy_number": "POL-7",
    "incident_date": "2026-03-14",
    "amount_cents": 125000,
    "description": "A branch fell on my car.",
}


def file_claim(actor=holder, expect=ClaimFiled, **changed):
    return SubmitClaim.by(actor, expect=expect, **{**BRANCH, **changed})


class ClaimsDeskU1(Journey):
    """File a claim"""

    manual = "systems/claims-desk/manuals/claims-desk.md#U1"
    starts_empty = True

    def steps(self):
        yield step(
            "Send `POST /api/claims` with `policy_number`, `incident_date`, `amount_cents` and "
            "`description`. The desk answers with your claim: its number, your four fields as you wrote"
            " them, the status `Submitted` and the version 1."
        )
        filed = yield file_claim()
        number = filed.claim["id"]
        assert number
        assert {name: filed.claim[name] for name in BRANCH} == BRANCH
        assert (filed.claim["status"], filed.claim["version"]) == ("Submitted", 1)
        yield step("Send `GET /api/claims/{id}` with that number. The same claim comes back.")
        shown = yield GetClaim.by(holder, expect=ClaimShown, id=number)
        assert shown.claim == filed.claim
        yield step("Send `GET /api/claims`. Your claim is in the list once.")
        listed = yield ListClaims.by(holder, expect=ClaimsListed)
        assert [each["id"] for each in listed.claims].count(number) == 1
        yield step("Result: you hold the number of a claim that the desk shows you again whenever you ask.")
        again = yield GetClaim.by(holder, expect=ClaimShown, id=number)
        assert again.claim == filed.claim


class ClaimsDeskU2(Journey):
    """Correct a claim that was refused"""

    manual = "systems/claims-desk/manuals/claims-desk.md#U2"
    starts_empty = True

    def steps(self):
        yield step(
            "Leave the policy number out by mistake, and send the date `14/03/2026`, an amount of 0 and"
            " no description. The desk names the four fields, each with a sentence that says what it "
            "needs."
        )
        refused = yield SubmitClaim.by(
            holder,
            expect=FieldsRefused,
            policy_number=None,
            incident_date="14/03/2026",
            amount_cents=0,
            description=None,
        )
        assert set(refused.errors) == set(BRANCH)
        assert all(sentence.endswith(".") for sentence in refused.errors.values())
        yield step("Send `GET /api/claims`. The refused claim is not in the list.")
        before = yield ListClaims.by(holder, expect=NoClaims)
        assert before.claims == []
        yield step(
            "Send the claim again with the four fields corrected. The desk answers with the claim and "
            "its number."
        )
        filed = yield file_claim()
        assert filed.claim["id"]
        assert {name: filed.claim[name] for name in BRANCH} == BRANCH
        yield step("Result: one claim is filed, with the corrected fields.")
        after = yield ListClaims.by(holder, expect=ClaimsListed)
        assert after.claims == [filed.claim]


class ClaimsDeskU3(Journey):
    """Find out whether a claim was already filed"""

    manual = "systems/claims-desk/manuals/claims-desk.md#U3"
    starts_empty = True

    def steps(self):
        first = yield file_claim()
        yield step(
            "Send the claim for the same policy and the same day, with an amount of 90000. The desk "
            "answers \"Duplicate Claim\"."
        )
        again = yield file_claim(expect=DuplicateClaim, amount_cents=90000)
        assert again.title == "Duplicate Claim"
        yield step(
            "Send `GET /api/claims`. The list holds one claim for that policy and that day, with the "
            "amount you asked for the first time."
        )
        listed = yield ListClaims.by(holder, expect=ClaimsListed)
        same = [
            each
            for each in listed.claims
            if (each["policy_number"], each["incident_date"]) == ("POL-7", "2026-03-14")
        ]
        assert [each["amount_cents"] for each in same] == [125000]
        yield step("Result: the accident is filed once, and the first claim is as you left it.")
        kept = yield GetClaim.by(holder, expect=ClaimShown, id=first.claim["id"])
        assert kept.claim == first.claim


class ClaimsDeskU4(Journey):
    """Keep a claim from other holders"""

    manual = "systems/claims-desk/manuals/claims-desk.md#U4"
    starts_empty = True

    def steps(self):
        own = yield file_claim(neighbour)
        other = yield file_claim(holder, description="A branch fell on the other car.")
        yield step(
            "The first holder sends `GET /api/claims`. The list holds their own claim, and the claim of"
            " the other holder is not there."
        )
        listed = yield ListClaims.by(neighbour, expect=ClaimsListed)
        assert [each["id"] for each in listed.claims] == [own.claim["id"]]
        yield step(
            "The first holder sends `GET /api/claims/{id}` with the number of the other claim. The desk"
            " answers \"Not Your Claim\" and shows none of its fields."
        )
        refused = yield GetClaim.by(neighbour, expect=NotYourClaim, id=other.claim["id"])
        assert refused.title == "Not Your Claim"
        assert not hasattr(refused, "claim")
        yield step("An adjuster sends `GET /api/claims`. Both claims are in the list.")
        every = yield ListClaims.by(adjuster, expect=ClaimsListed)
        assert {own.claim["id"], other.claim["id"]} <= {each["id"] for each in every.claims}
        yield step("Result: each holder sees their own claim, and the adjuster sees both.")
        theirs = yield ListClaims.by(holder, expect=ClaimsListed)
        assert [each["id"] for each in theirs.claims] == [other.claim["id"]]


class ClaimsDeskU5(Journey):
    """Decide a claim"""

    manual = "systems/claims-desk/manuals/claims-desk.md#U5"
    starts_empty = True

    def steps(self):
        filed = yield file_claim()
        number = filed.claim["id"]
        yield step("The adjuster sends `GET /api/claims/{id}`. The claim is `Submitted`, at version 1.")
        read = yield GetClaim.by(adjuster, expect=ClaimShown, id=number)
        assert (read.claim["status"], read.claim["version"]) == ("Submitted", 1)
        yield step(
            "The adjuster sends `POST /api/claims/{id}/decision` with `approve`, the version 1 and a "
            "note. The claim comes back `Approved`, at version 2, with the note."
        )
        note = "The photos show the damage."
        decided = yield DecideClaim.by(
            adjuster, expect=NotedClaimApproved, id=number, decision="approve", version=1, note=note
        )
        assert (decided.claim["status"], decided.claim["version"]) == ("Approved", 2)
        assert decided.claim["decision_note"] == note
        yield step("The holder sends `GET /api/claims/{id}`. They see `Approved` and the note.")
        seen = yield GetClaim.by(holder, expect=NotedClaimShown, id=number)
        assert (seen.claim["status"], seen.claim["decision_note"]) == ("Approved", note)
        yield step(
            "The holder sends a decision for a number that no claim has. The desk answers \"Adjusters "
            "Only\"."
        )
        refused = yield DecideClaim.by(
            holder, expect=AdjustersDecide, id="cl-9999", decision="approve", version=1
        )
        assert refused.title == "Adjusters Only"
        yield step("Result: the holder reads the verdict on their own claim and can't give one.")
        verdict = yield GetClaim.by(holder, expect=NotedClaimShown, id=number)
        assert verdict.claim == decided.claim


class ClaimsDeskU6(Journey):
    """Decide a claim a colleague already decided"""

    manual = "systems/claims-desk/manuals/claims-desk.md#U6"
    starts_empty = True

    def steps(self):
        filed = yield file_claim()
        number = filed.claim["id"]
        first = yield GetClaim.by(adjuster, expect=ClaimShown, id=number)
        second = yield GetClaim.by(colleague, expect=ClaimShown, id=number)
        assert (first.claim["version"], second.claim["version"]) == (1, 1)
        yield step(
            "The first adjuster approves the claim with the version 1. The claim comes back `Approved`,"
            " at version 2."
        )
        approved = yield DecideClaim.by(
            adjuster, expect=ClaimApproved, id=number, decision="approve", version=1, note=None
        )
        assert (approved.claim["status"], approved.claim["version"]) == ("Approved", 2)
        yield step("The second adjuster denies it with the version 1. The desk answers \"Stale Decision\".")
        stale = yield DecideClaim.by(
            colleague, expect=StaleDecision, id=number, decision="deny", version=1, note=None
        )
        assert stale.title == "Stale Decision"
        yield step(
            "The second adjuster sends `GET /api/claims/{id}`. The claim is still `Approved`, at "
            "version 2."
        )
        still = yield GetClaim.by(colleague, expect=ClaimShown, id=number)
        assert (still.claim["status"], still.claim["version"]) == ("Approved", 2)
        yield step(
            "The second adjuster denies it with the version 2. The claim comes back `Denied`, at "
            "version 3."
        )
        denied = yield DecideClaim.by(
            colleague, expect=ClaimDenied, id=number, decision="deny", version=2, note=None
        )
        assert (denied.claim["status"], denied.claim["version"]) == ("Denied", 3)
        yield step("Result: the second verdict landed only after its adjuster had read the first.")
        last = yield GetClaim.by(adjuster, expect=ClaimShown, id=number)
        assert last.claim == denied.claim


class ClaimsDeskU7(Journey):
    """Ask without a good proof"""

    manual = "systems/claims-desk/manuals/claims-desk.md#U7"
    starts_empty = True

    def steps(self):
        yield step("Send `GET /api/claims` with no proof. The desk answers \"Unauthorized\" and shows no claim.")
        unproven = yield ListClaims.by(None, expect=NoBearerToken)
        assert unproven.title == "Unauthorized"
        assert not hasattr(unproven, "claims")
        yield step(
            "Send a claim with a proof that is out of date. The desk answers \"Unauthorized\", and the "
            "answer does not repeat the proof."
        )
        stale = yield file_claim(lapsed, expect=TokenNotAccepted)
        assert stale.title == "Unauthorized"
        assert "eyJ" not in stale.text
        yield step("Sign in again and send `GET /api/claims`. The claim of step 2 is not in the list.")
        listed = yield ListClaims.by(holder, expect=NoClaims)
        assert [each for each in listed.claims if each["description"] == BRANCH["description"]] == []
        yield step("Result: nothing was read and nothing was filed until you had a good proof.")
        assert listed.claims == []


class ClaimsDeskU8(Journey):
    """Find the desk as you left it after a restart"""

    manual = "systems/claims-desk/manuals/claims-desk.md#U8"
    starts_empty = True

    def steps(self):
        filed = yield file_claim()
        number = filed.claim["id"]
        note = "The photos show the damage."
        approved = yield DecideClaim.by(
            adjuster, expect=NotedClaimApproved, id=number, decision="approve", version=1, note=note
        )
        yield step("The desk restarts.")
        yield restart("api")
        health = yield GetHealth.by(None)
        assert health.status == "ok"
        yield step(
            "The holder sends `GET /api/claims/{id}`. The claim is still `Approved`, at version 2, with"
            " its note."
        )
        shown = yield GetClaim.by(holder, expect=NotedClaimShown, id=number)
        assert (shown.claim["status"], shown.claim["version"]) == ("Approved", 2)
        assert shown.claim["decision_note"] == note
        yield step("Result: neither the claim nor its verdict was lost.")
        assert shown.claim == approved.claim
