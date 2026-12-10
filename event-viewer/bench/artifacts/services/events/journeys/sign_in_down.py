from datetime import date

from ostler.book import Journey
from ostler.book.dependencies import Answers

from ..cast import ALICE
from ..endpoints import ReadEvents
from ..model.dependencies import JWKS, SIGN_IN


class SignInDown(Journey):
    """The sign-in service fails to give its keys. Alice reads the list and the API answers 503 sign-in unavailable,
    since it cannot check the token."""

    def steps(self, today: date):
        yield Answers(SIGN_IN, "GET", JWKS, status=503)
        yield ReadEvents(by=ALICE)
