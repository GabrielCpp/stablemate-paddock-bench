from typing import assert_never

from ostler.servicebook import Answer, Endpoint, Field, From, Listed, Nothing, Opaque
from services.third_party.auth0.api.tokens.action import NotProven, ProvePerson, Proven
from services.third_party.auth0.model.records import User


class Token(Answer, code=200):
    access_token: str
    expires_in: int


class WrongPassword(Answer, code=403, shape={"error_description": "Wrong email or password."}):
    pass


class SignInWithPassword(Endpoint):
    """Gives a person a token for their email and password."""

    route = "POST /oauth/token"
    takes = {
        "grant_type": Field(str, one_of=("password",)),
        "username": User.email,
        "password": User.password,
        "client_id": Field(str),
        "client_secret": Field(str),
        "audience": Field(str),
    }
    proved: ProvePerson.Outcome = From(ProvePerson)
    source = "https://auth0.com/docs/get-started/authentication-and-authorization-flow/resource-owner-password-flow"

    def result(self) -> tuple[Token, Nothing] | WrongPassword:
        match self.proved:
            case NotProven():
                return WrongPassword()
            case Proven():
                return Token(access_token=Opaque(why="the vendor signs it"), expires_in=Field(int)), Nothing("it changes nothing the book keeps")
            case _:
                assert_never(self.proved)


class KeysPublished(Answer, code=200, shape={"keys": Listed({"kid": Opaque(), "n": Opaque(), "e": Opaque()})}):
    pass


class ReadSigningKeys(Endpoint):
    """Publishes the keys that prove a token was signed here."""

    route = "GET /.well-known/jwks.json"
    source = "https://auth0.com/docs/secure/tokens/json-web-tokens/json-web-key-sets"

    def result(self) -> KeysPublished:
        return KeysPublished()
