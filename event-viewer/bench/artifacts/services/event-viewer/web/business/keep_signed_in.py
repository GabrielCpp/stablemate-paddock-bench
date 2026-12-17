from ostler.book import Action, From, Gives, OneOf, Writes
from services.third_party.auth0.ui.sign_in.screen import SignInPage
from ..state.session import Session

class KeepSignedIn(Action):
    """Gives the page a token to read with, for as long as the reader's session lasts."""
    session = From(Session, code="web/src/routes/+page.svelte::signIn")
    code = OneOf("none", "good", "fails", of=SignInPage, code="web/src/routes/+page.svelte")
    token = OneOf("renewed", "ended", of=SignInPage, code="web/src/routes/+page.svelte::refresh")
    service = From(SignInPage, "does not answer", code="web/src/routes/+page.svelte::refresh")
    source = "web/src/routes/+page.svelte"

    def result(session, code, token, service):
        if code == "fails":
            return Gives("sign-in failed")
        if session == "not signed in" and code == "none":
            return Gives("must sign in")
        if service == "does not answer":
            return Gives("no token")
        if token == "ended":
            return Gives("must sign in")
        if code == "good":
            return Gives("a token"), Writes(Session, "signed in")
        return Gives("a token")
