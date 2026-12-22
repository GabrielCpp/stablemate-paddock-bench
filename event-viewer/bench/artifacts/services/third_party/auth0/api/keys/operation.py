from ostler.servicebook import Answer, Endpoint, Field, Nothing, Opaque
from services.third_party.auth0.model.actors import admin


class KeyRotated(Answer, code=201):
    kid: str
    cert: str


class RotateSigningKey(Endpoint):
    """Signs new tokens with the next key, which was already published, and publishes one to follow it."""

    route = "POST /api/v2/keys/signing/rotate"
    by = admin
    source = "https://auth0.com/docs/api/management/v2/keys/post-signing-keys"

    def result(self) -> tuple[KeyRotated, Nothing]:
        return KeyRotated(kid=Opaque(why="the vendor names the key"), cert=Field(str)), Nothing("the book keeps no state of the vendor's keys")
