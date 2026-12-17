from ostler.book import Answer, Endpoint, Field, Listed, Opaque
from .action import ProvePerson, WrongPassword

token = {"access_token": Opaque(why="the vendor signs it"), "expires_in": Field(int)}

class SignInWithPassword(Endpoint):
    """Gives a person a token for their email and password."""
    route = "POST /oauth/token"
    takes = {**ProvePerson.takes, "client_id": Field(str), "client_secret": Field(str),
             "audience": Field(str)}
    does = ProvePerson
    answers = (Answer(200, token), Answer(403, refuses=WrongPassword))
    source = "https://auth0.com/docs/api/authentication/resource-owner-password-flow"

class SignInAsProgram(Endpoint):
    """Gives a program a token for its secret."""
    route = "POST /oauth/token"
    takes = {"grant_type": Field(str, one_of=("client_credentials",)), "client_id": Field(str),
             "client_secret": Field(str), "audience": Field(str)}
    answers = (Answer(200, token),)
    source = "https://auth0.com/docs/api/authentication/client-credentials-flow"

class ReadSigningKeys(Endpoint):
    """Publishes the keys that prove a token was signed here."""
    route = "GET /.well-known/jwks.json"
    answers = (Answer(200, {"keys": Listed({"kid": Opaque(), "n": Opaque(), "e": Opaque()})}),)
    source = "https://auth0.com/docs/secure/tokens/json-web-tokens/json-web-key-sets"
