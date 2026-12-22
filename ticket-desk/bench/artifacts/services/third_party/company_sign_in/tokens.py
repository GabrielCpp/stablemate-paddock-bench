from ostler.servicebook import Answer, Endpoint, Field, Nothing, Opaque


class Token(Answer, code=200, shape="<token>"):
    token: str = Opaque(why="the service signs it")


class TokenOf(Endpoint):
    """Gives the token of a person of the sample, without a page to pick them on."""

    route = "GET /tokens/{email}"
    takes = {"email": Field(str)}
    source = "https://openid.net/specs/openid-connect-core-1_0.html"

    def result(self) -> Token:
        return Token(token=Opaque(why="the service signs it"))


class SignedIn(Answer, code=200):
    access_token: str
    id_token: str
    refresh_token: str
    token_type: str
    expires_in: int
    scope: str


class ExchangeCode(Endpoint):
    """Changes the code a sign-in page gave for the tokens of the person."""

    route = "POST /token"
    takes = {"grant_type": Field(str, one_of=("authorization_code",)), "code": Opaque(), "redirect_uri": Field(str),
             "client_id": Field(str), "code_verifier": Opaque()}
    source = "https://openid.net/specs/openid-connect-core-1_0.html"

    def result(self) -> tuple[SignedIn, Nothing]:
        signed = Opaque(why="the service signs it")
        return SignedIn(access_token=signed, id_token=signed, refresh_token=Opaque(why="the service draws it"),
                        token_type="Bearer", expires_in=Field(int), scope=Field(str)), Nothing("the code is spent")
