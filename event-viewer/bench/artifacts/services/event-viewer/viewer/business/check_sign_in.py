from ostler.book import Action, From, Gives, OneOf, Writes
from services.third_party.auth0.api.tokens.operation import ReadSigningKeys
from ..state.signing_keys import SigningKeys

class CheckSignIn(Action):
    """Says whether a token belongs to somebody who signed in."""
    token = OneOf("good", "missing", "for another audience", "expired", alone="the caller sends it",
                  code="viewer/auth.go::Verify")
    signed_by = OneOf("a key kept here", "a key published since", "a key nobody published",
                      of=ReadSigningKeys, code="viewer/auth.go::key")
    keys = From(SigningKeys, code="viewer/auth.go::key")
    service = OneOf("answers", "does not answer", of=ReadSigningKeys, code="viewer/auth.go::refresh")
    source = "viewer/auth.go::Verify"

    def result(token, signed_by, keys, service):
        if token == "missing":
            return Gives("not signed in")
        fetches = (keys == "old or never fetched"
                   or keys == "fresh" and signed_by != "a key kept here")
        if fetches and service == "does not answer":
            return Gives("sign-in unreachable")
        known = signed_by == "a key kept here" or fetches and signed_by == "a key published since"
        said = Gives("signed in" if known and token == "good" else "not signed in")
        if fetches:
            return said, Writes(SigningKeys, "fetched under ten seconds ago")
        return said
