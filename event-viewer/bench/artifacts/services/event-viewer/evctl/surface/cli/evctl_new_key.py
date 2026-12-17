from ostler.book import Answer, Command, From, OneOf, Setting
from services.third_party.auth0.api.tokens.operation import SignInAsProgram
from ...business.make_key import MakeKey

class EvctlNewKey(Command):
    """Changes the key that signs readers in, to see that the API picks the new one up."""
    typed = "evctl new-key"
    words = OneOf("none", "any", alone="the person types them", code="evctl/new_key.go::newKey")
    domain = Setting("AUTH0_DOMAIN", of=SignInAsProgram, code="evctl/new_key.go::newKey")
    client = Setting("EVCTL_CLIENT_ID", of=SignInAsProgram, code="evctl/new_key.go::newKey")
    password = Setting("EVCTL_CLIENT_SECRET", of=SignInAsProgram, code="evctl/new_key.go::newKey")
    made = From(MakeKey)
    source = "evctl/new_key.go::newKey"

    def result(words, domain, client, password, made):
        if words == "any":
            return Answer(2, "usage: evctl new-key")
        if domain != "given":
            return Answer(2, "AUTH0_DOMAIN is not set")
        if client != "given":
            return Answer(2, "EVCTL_CLIENT_ID is not set")
        if password != "given":
            return Answer(2, "EVCTL_CLIENT_SECRET is not set")
        if made == "does not answer":
            return Answer(1, "the sign-in service did not answer: <why>")
        if made == "answers something that is not JSON":
            return Answer(1, "the sign-in service answered something that is not JSON: <why>")
        if made == "refused":
            return Answer(1, "the sign-in service answered <code>: <why>")
        return Answer(0, "new tokens are signed by <key id>")
