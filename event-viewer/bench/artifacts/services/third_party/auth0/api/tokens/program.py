from typing import Literal

from ostler.servicebook import Answer, Condition, Endpoint, Field, Nothing, Opaque
from services.third_party.auth0.model.records import User


class ProgramToken(Answer, code=200):
    access_token: str
    expires_in: int


class ProgramDenied(Answer, code=401, shape={"error": "access_denied"}):
    pass


class SignInAsProgram(Endpoint):
    """Gives a program a token for its secret."""

    route = "POST /oauth/token"
    takes = {
        "grant_type": Field(str, one_of=("client_credentials",)),
        "client_id": Field(str),
        "client_secret": Field(str),
        "audience": Field(str),
    }
    client: Literal["its own secret", "another secret"] = Condition(
        {"its own secret": User, "another secret": User.password}
    )
    source = "https://auth0.com/docs/get-started/authentication-and-authorization-flow/client-credentials-flow"

    def result(self) -> tuple[ProgramToken, Nothing] | ProgramDenied:
        if self.client == "another secret":
            return ProgramDenied()
        return ProgramToken(access_token=Opaque(why="the vendor signs it"), expires_in=Field(int)), Nothing("it changes nothing the book keeps")
