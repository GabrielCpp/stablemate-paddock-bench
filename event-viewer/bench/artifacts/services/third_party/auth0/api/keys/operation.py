from ostler.book import Answer, Endpoint, Field, Opaque
from ...model.actors import admin

class RotateSigningKey(Endpoint):
    """Signs new tokens with the next key, which was already published, and publishes one to follow it."""
    route = "POST /api/v2/keys/signing/rotate"
    by = admin
    answers = (Answer(201, {"kid": Opaque(why="the vendor names the key"), "cert": Field(str)}),)
    source = "https://auth0.com/docs/api/management/v2/keys/post-signing-keys"
