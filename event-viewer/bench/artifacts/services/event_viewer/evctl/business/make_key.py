from __future__ import annotations

from typing import Literal

from ostler.servicebook import Action, From, Gives, Sends, Writes, address, secret
from services.event_viewer.viewer.model.key_in_use import KeyInUse
from services.third_party.auth0.api.keys.operation import RotateSigningKey
from services.third_party.auth0.api.tokens.program import ProgramDenied, ProgramToken, SignInAsProgram


class Made(Gives):
    pass


class SignInRefused(Gives):
    pass


class SignInSilent(Gives):
    pass


class SignInGarbled(Gives):
    pass


class MakeKey(Action):
    """Has the sign-in service sign new tokens with a key no program has read yet."""

    type Outcome = Made | SignInRefused | SignInSilent | SignInGarbled
    secret: Literal["good", "refused"] = From(
        SignInAsProgram,
        sends={"grant_type": "client_credentials", "client_id": secret("admin-client"),
               "client_secret": secret("admin"), "audience": address("api", "/api/v2/")},
        collapse={"good": (ProgramToken,), "refused": (ProgramDenied,)},
        code="evctl/new_key.go::newKey")
    service: Literal["answered", "does not answer", "answers something that is not JSON"] = From(
        RotateSigningKey, "does not answer", "answers something that is not JSON", code="evctl/new_key.go::ask")
    source = "evctl/new_key.go::newKey"

    def result(self) -> MakeKey.Outcome | tuple[Made, Sends, Writes]:
        if self.service == "does not answer":
            return SignInSilent()
        if self.service == "answers something that is not JSON":
            return SignInGarbled()
        if self.secret == "refused":
            return SignInRefused()
        return Made(), Sends(RotateSigningKey), Writes(KeyInUse, "made since the API read the keys")
