from __future__ import annotations

from typing import Literal

from ostler.servicebook import Action, From, Gives, OneOf, Writes
from services.event_viewer.web.model.session import Session
from services.third_party.auth0.ui.sign_in.screen import SignInPage


class SignInFailed(Gives):
    pass


class MustSignIn(Gives):
    pass


class NoToken(Gives):
    pass


class HasToken(Gives):
    pass


class KeepSignedIn(Action):
    """Gives the page a token to read with, for as long as the reader's session lasts."""

    type Outcome = SignInFailed | MustSignIn | NoToken | HasToken
    session: Session.Value = From(Session, code="web/src/routes/+page.svelte::signIn")
    code: Literal["none", "good", "fails"] = OneOf(
        "none", "good", "fails", of=SignInPage, code="web/src/routes/+page.svelte")
    token: Literal["renewed", "ended"] = OneOf(
        "renewed", "ended", of=SignInPage, code="web/src/routes/+page.svelte::refresh")
    service: Literal["answered", "does not answer"] = From(
        SignInPage, "does not answer", code="web/src/routes/+page.svelte::refresh")
    source = "web/src/routes/+page.svelte"

    def result(self) -> KeepSignedIn.Outcome | tuple[HasToken, Writes]:
        if self.code == "fails":
            return SignInFailed()
        if self.session == "not signed in" and self.code == "none":
            return MustSignIn()
        if self.service == "does not answer":
            return NoToken()
        if self.token == "ended":
            return MustSignIn()
        if self.code == "good":
            return HasToken(), Writes(Session, "signed in")
        return HasToken()
