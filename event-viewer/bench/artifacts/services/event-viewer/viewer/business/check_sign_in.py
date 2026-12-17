from ostler.book import Action, From, Gives, OneOf, Writes
from services.third_party.auth0.api.tokens.operation import ReadSigningKeys
from ..state.key_in_use import KeyInUse
from ..state.signing_keys import SigningKeys

class CheckSignIn(Action):
    """Says whether a token belongs to somebody who signed in."""
    token = OneOf("good", "missing", "for another audience", "expired", "signed by a key nobody published",
                  alone="the caller sends it", code="viewer/auth.go::Verify")
    key = From(KeyInUse, code="viewer/auth.go::key")
    keys = From(SigningKeys, code="viewer/auth.go::key")
    service = From(ReadSigningKeys, "does not answer", code="viewer/auth.go::refresh")
    source = "viewer/auth.go::Verify"

    def result(token, key, keys, service):
        if token == "missing":
            return Gives("not signed in")
        forged = token == "signed by a key nobody published"
        held = key == "held by the API" and not forged
        fetches = keys == "old or never fetched" or keys == "fresh" and not held
        if fetches and service == "does not answer":
            return Gives("sign-in unreachable")
        known = held or fetches and not forged
        said = Gives("signed in" if known and token == "good" else "not signed in")
        if not fetches:
            return said
        read = Writes(SigningKeys, "fetched under ten seconds ago")
        if key == "held by the API":
            return said, read
        return said, read, Writes(KeyInUse, "held by the API")
