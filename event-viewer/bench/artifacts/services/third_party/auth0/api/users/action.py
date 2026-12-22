from typing import Literal

from ostler.servicebook import Action, Condition, Gives, Writes
from services.third_party.auth0.model.accounts import Accounts
from services.third_party.auth0.model.records import User


class UserAdded(Gives):
    pass


class EmailInUse(Gives):
    pass


class AddUser(Action):
    """Makes the account of a person."""

    type Outcome = UserAdded | EmailInUse
    account: Literal["new", "taken"] = Condition({"new": User, "taken": User.email})
    source = "https://auth0.com/docs/api/management/v2/users/post-users"

    def result(self) -> tuple[UserAdded, Writes] | EmailInUse:
        if self.account == "taken":
            return EmailInUse()
        return UserAdded(), Writes(Accounts, Accounts.Value.KEPT)
