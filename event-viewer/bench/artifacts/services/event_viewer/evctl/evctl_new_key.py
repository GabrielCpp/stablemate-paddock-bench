from __future__ import annotations

from typing import Literal, assert_never

from ostler.servicebook import Answer, Command, From, OneOf, Setting
from services.event_viewer.evctl.business.make_key import (
    Made,
    MakeKey,
    SignInGarbled,
    SignInRefused,
    SignInSilent,
)
from services.third_party.auth0.api.tokens.program import SignInAsProgram


class NewKeyUsage(Answer, code=2, shape="usage: evctl new-key"):
    pass


class DomainUnset(Answer, code=2, shape="AUTH0_DOMAIN is not set"):
    pass


class ClientUnset(Answer, code=2, shape="EVCTL_CLIENT_ID is not set"):
    pass


class SecretUnset(Answer, code=2, shape="EVCTL_CLIENT_SECRET is not set"):
    pass


class SilentService(Answer, code=1, shape="the sign-in service did not answer: <why>"):
    pass


class GarbledService(Answer, code=1, shape="the sign-in service answered something that is not JSON: <why>"):
    pass


class RefusingService(Answer, code=1, shape="the sign-in service answered <code>: <why>"):
    pass


class NewKeyMade(Answer, code=0, shape="new tokens are signed by <key id>"):
    pass


class EvctlNewKey(Command):
    """Changes the key that signs readers in, to see that the API picks the new one up."""

    type Outcome = (
        NewKeyUsage | DomainUnset | ClientUnset | SecretUnset | SilentService | GarbledService | RefusingService
        | NewKeyMade)
    typed = "evctl new-key"
    words: Literal["none", "any"] = OneOf("none", "any", alone="the person types them", code="evctl/new_key.go::newKey")
    domain: Literal["given", "empty", "missing"] = Setting(
        "AUTH0_DOMAIN", of=SignInAsProgram, code="evctl/new_key.go::newKey")
    client: Literal["given", "empty", "missing"] = Setting(
        "EVCTL_CLIENT_ID", of=SignInAsProgram, code="evctl/new_key.go::newKey")
    password: Literal["given", "empty", "missing"] = Setting(
        "EVCTL_CLIENT_SECRET", of=SignInAsProgram, code="evctl/new_key.go::newKey")
    made: MakeKey.Outcome = From(MakeKey)
    source = "evctl/new_key.go::newKey"

    def result(self) -> EvctlNewKey.Outcome:
        if self.words == "any":
            return NewKeyUsage()
        if self.domain != "given":
            return DomainUnset()
        if self.client != "given":
            return ClientUnset()
        if self.password != "given":
            return SecretUnset()
        match self.made:
            case SignInSilent():
                return SilentService()
            case SignInGarbled():
                return GarbledService()
            case SignInRefused():
                return RefusingService()
            case Made():
                return NewKeyMade()
            case _:
                assert_never(self.made)
