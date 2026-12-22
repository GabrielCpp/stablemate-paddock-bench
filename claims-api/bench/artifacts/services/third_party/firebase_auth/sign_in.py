from ostler.servicebook import Answer, Endpoint, Field, Opaque
from services.third_party.firebase_auth.service import auth_entry, lapsed_entry


class SignedIn(Answer, code=200):
    idToken: str = Opaque(why="the identity provider mints it for the person who signed in")


class SignInWithPassword(Endpoint):
    """Signs a person in by email and password and answers their ID token."""

    entry = auth_entry
    route = "POST /identitytoolkit.googleapis.com/v1/accounts:signInWithPassword?key=fake-api-key"
    takes = {"email": Field(str), "password": Field(str), "returnSecureToken": Field(bool)}
    source = "https://firebase.google.com/docs/reference/rest/auth::sign-in-email-password"

    def result(self) -> SignedIn:
        return SignedIn()


class SignInLapsed(Endpoint):
    """Signs a person in and answers an ID token whose expiry is already an hour past."""

    entry = lapsed_entry
    route = "POST /identitytoolkit.googleapis.com/v1/accounts:signInWithPassword?key=fake-api-key"
    takes = {"email": Field(str), "password": Field(str), "returnSecureToken": Field(bool)}
    source = "https://firebase.google.com/docs/reference/rest/auth::sign-in-email-password"

    def result(self) -> SignedIn:
        return SignedIn()
