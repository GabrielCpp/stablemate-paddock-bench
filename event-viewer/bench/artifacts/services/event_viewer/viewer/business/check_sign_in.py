from __future__ import annotations

from typing import Literal

from ostler.servicebook import Action, From, Gives, OneOf, Writes
from services.event_viewer.viewer.model.key_in_use import KeyInUse
from services.event_viewer.viewer.model.signing_keys import SigningKeys
from services.third_party.auth0.api.tokens.operation import ReadSigningKeys


class SignedIn(Gives):
    pass


class NotSignedIn(Gives):
    pass


class SignInUnreachable(Gives):
    pass


class CheckSignIn(Action):
    """Says whether a token belongs to somebody who signed in."""

    type Outcome = SignedIn | NotSignedIn | SignInUnreachable
    token: Literal["good", "missing", "for another audience", "expired", "signed by a key nobody published"] = OneOf(
        "good", "missing", "for another audience", "expired", "signed by a key nobody published",
        alone="the caller sends it", code="viewer/auth.go::Verify")
    key: KeyInUse.Value = From(KeyInUse, code="viewer/auth.go::key")
    keys: SigningKeys.Value = From(SigningKeys, code="viewer/auth.go::key")
    service: Literal["answered", "does not answer"] = From(
        ReadSigningKeys, "does not answer", code="viewer/auth.go::refresh")
    source = "viewer/auth.go::Verify"

    def result(self) -> CheckSignIn.Outcome | tuple[CheckSignIn.Outcome, Writes] | tuple[CheckSignIn.Outcome, Writes, Writes]:
        if self.token == "missing":
            return NotSignedIn()
        forged = self.token == "signed by a key nobody published"
        held = self.key == "held by the API" and not forged
        fetches = self.keys == "old or never fetched" or self.keys == "fresh" and not held
        if fetches and self.service == "does not answer":
            return SignInUnreachable()
        known = held or fetches and not forged
        said = SignedIn() if known and self.token == "good" else NotSignedIn()
        if not fetches:
            return said
        read = Writes(SigningKeys, "fetched under ten seconds ago")
        if self.key == "held by the API":
            return said, read
        return said, read, Writes(KeyInUse, "held by the API")
