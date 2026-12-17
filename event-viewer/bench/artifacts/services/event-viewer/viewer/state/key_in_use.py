from ostler.book import State
from services.third_party.auth0.api.tokens.operation import ReadSigningKeys

class KeyInUse(State):
    """The key that signs new tokens, set against the keys the API holds."""
    where = ReadSigningKeys
    permitted = ("held by the API", "made since the API read the keys")
