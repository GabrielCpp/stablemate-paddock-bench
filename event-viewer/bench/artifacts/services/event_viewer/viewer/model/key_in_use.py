from enum import StrEnum

from ostler.servicebook import State
from services.third_party.auth0.api.tokens.operation import ReadSigningKeys


class KeyInUse(State):
    """The key that signs new tokens, set against the keys the API holds."""

    where = ReadSigningKeys

    class Value(StrEnum):
        HELD = "held by the API"
        MADE = "made since the API read the keys"
