from ostler.book import InBrowser, State
from services.third_party.auth0.ui.sign_in.screen import SignInPage

class Session(State):
    """The reader's tokens. They outlive the page, and every tab of the browser shares them."""
    where = InBrowser("local storage")
    copy_of = SignInPage
    permitted = ("signed in", "not signed in")
