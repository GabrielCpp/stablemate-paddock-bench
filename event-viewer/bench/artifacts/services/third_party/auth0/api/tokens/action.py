from __future__ import annotations

from typing import Literal

from ostler.servicebook import Action, Condition, Gives
from services.third_party.auth0.api.users.fixtures import new_user
from services.third_party.auth0.model.records import User


class Proven(Gives):
    pass


class NotProven(Gives):
    pass


class ProvePerson(Action):
    """Gives a person the proof of who they are."""

    type Outcome = Proven | NotProven
    account: Literal["theirs", "nobody's"] = Condition({"theirs": new_user, "nobody's": User.password})
    source = "https://auth0.com/docs/get-started/authentication-and-authorization-flow/resource-owner-password-flow"

    def result(self) -> ProvePerson.Outcome:
        if self.account == "nobody's":
            return NotProven()
        return Proven()
