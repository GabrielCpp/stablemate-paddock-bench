from ostler.servicebook import Answer, Opaque
from services.claims_api.api.model.claim import Claim, DecisionNote

NOTED_CLAIM = {**Claim.fields(), "decision_note": DecisionNote.decision_note}


class NoBearerToken(
    Answer, code=401, shape={"title": "Unauthorized", "detail": "The request carried no bearer token."}
):
    pass


class TokenNotAccepted(Answer, code=401, shape={"title": "Unauthorized", "detail": "The bearer token was not accepted."}):
    pass


class AdjustersDecide(
    Answer, code=403, shape={"title": "Adjusters Only", "detail": "Deciding a claim is an adjuster action."}
):
    pass


class AdjustersEmpty(
    Answer, code=403, shape={"title": "Adjusters Only", "detail": "Emptying the ledger is an adjuster action."}
):
    pass


class NotYourClaim(
    Answer, code=403, shape={"title": "Not Your Claim", "detail": "The claim is on file and belongs to another holder."}
):
    pass


class NoSuchClaim(Answer, code=404, shape={"title": "No Such Claim"}):
    pass


class DuplicateClaim(
    Answer,
    code=409,
    shape={
        "title": "Duplicate Claim",
        "detail": "A claim for this policy and incident date is already on file.",
    },
):
    pass


class StaleDecision(
    Answer,
    code=409,
    shape={
        "title": "Stale Decision",
        "detail": "The claim has changed since it was read. Re-read it and decide again.",
    },
):
    pass


class MalformedBody(Answer, code=400, shape={"title": "Malformed Request", "detail": "The body was not a JSON object."}):
    pass


class FieldsRefused(Answer, code=422):
    errors: dict = Opaque(dict, why="one sentence for each refused field, keyed by the field's name")
