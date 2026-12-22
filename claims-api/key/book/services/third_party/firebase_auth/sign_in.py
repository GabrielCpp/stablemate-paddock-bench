from ostler.servicebook import Answer, Endpoint, Field, Opaque
from services.third_party.firebase_auth.service import emulator, past


class SignedInTokens(Answer, code=200):
    idToken: str = Opaque(why="the vendor signs it")
    refreshToken: str = Opaque(why="the vendor issues it")
    expiresIn: str = Field(str)


class ExpiredToken(Answer, code=200):
    idToken: str = Opaque(why="the vendor signed it, and its hour is over")


class SignInWithPassword(Endpoint):
    """Gives a person a proof of who they are for their email address and password."""

    entry = emulator
    route = "POST /identitytoolkit.googleapis.com/v1/accounts:signInWithPassword?key=fake-api-key"
    takes = {"email": Field(str), "password": Field(str), "returnSecureToken": Field(bool)}
    source = "https://firebase.google.com/docs/reference/rest/auth#section-sign-in-email-password"

    def result(self) -> SignedInTokens:
        return SignedInTokens()


class SignInLongAgo(Endpoint):
    """Gives a person the proof they would hold had they signed in two hours ago."""

    entry = past
    route = "POST /signInWithPassword"
    takes = {"email": Field(str), "password": Field(str)}
    source = "https://firebase.google.com/docs/reference/rest/auth#section-sign-in-email-password"

    def result(self) -> ExpiredToken:
        return ExpiredToken()
