from enum import StrEnum

from ostler.servicebook import InBrowser, State
from services.third_party.auth0.ui.sign_in.screen import SignInPage


class Session(State):
    """The reader's tokens. They outlive the page, and every tab of the browser shares them."""

    where = InBrowser("local storage")
    copy_of = SignInPage

    class Value(StrEnum):
        SIGNED_IN = "signed in"
        NOT_SIGNED_IN = "not signed in"
