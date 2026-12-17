from ostler.book import Action, From, Gives, OneOf, Sends, Writes
from services.third_party.auth0.api.keys.operation import RotateSigningKey
from services.third_party.auth0.api.tokens.operation import SignInAsProgram
from ...viewer.state.key_in_use import KeyInUse

class MakeKey(Action):
    """Has the sign-in service sign new tokens with a key no program has read yet."""
    secret = OneOf("good", "refused", of=SignInAsProgram, code="evctl/new_key.go::newKey")
    service = From(RotateSigningKey, "does not answer", "answers something that is not JSON",
                   code="evctl/new_key.go::ask")
    source = "evctl/new_key.go::newKey"

    def result(secret, service):
        if service != "answered":
            return service
        if secret == "refused":
            return Gives("refused")
        return Gives("made"), Sends(RotateSigningKey), Writes(KeyInUse, "made since the API read the keys")
