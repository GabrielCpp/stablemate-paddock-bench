from ostler.servicebook import Answer, Opaque


class NoBearerToken(
    Answer, code=401, shape={"title": "Unauthorized", "detail": "The request carried no bearer token."}
):
    pass


class TokenNotAccepted(Answer, code=401, shape={"title": "Unauthorized", "detail": "The bearer token was not accepted."}):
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


class MalformedBody(Answer, code=400, shape={"title": "Malformed Request", "detail": "The body was not a JSON object."}):
    pass


class FieldsRefused(Answer, code=422):
    errors: dict = Opaque(dict, why="one sentence for each refused field, keyed by the field's name")
