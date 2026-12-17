from ostler.book import Action, From, Gives, OneOf, Writes
from services.third_party.auth0.ui.sign_in.screen import SignInPage
from ..state.session import Session

class KeepSignedIn(Action):
    """Gives the page a token to read with, for as long as the reader's session lasts."""
    session = From(Session, code="web/src/routes/+page.svelte::signIn")
    code = OneOf("none", "good", "fails", of=SignInPage, code="web/src/routes/+page.svelte")
    token = OneOf("renewed", "ended", "cannot be renewed", of=SignInPage,
                  code="web/src/routes/+page.svelte::refresh")
    source = "web/src/routes/+page.svelte"

    def result(session, code, token):
        if code == "fails":
            return Gives("sign-in failed")
        if session == "not signed in" and code == "none":
            return Gives("must sign in")
        if token == "ended":
            return Gives("must sign in")
        if token == "cannot be renewed":
            return Gives("no token")
        if code == "good":
            return Gives("a token"), Writes(Session, "signed in")
        return Gives("a token")
