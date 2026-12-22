from typing import assert_never

from ostler.servicebook import Answer, Endpoint, Field, From
from services.third_party.auth0.api.users.action import AddUser, EmailInUse, UserAdded
from services.third_party.auth0.model.actors import admin
from services.third_party.auth0.model.records import User


class UserCreated(Answer, code=201):
    user_id: str
    email: str


class EmailTaken(Answer, code=409, shape={"message": "The user already exists."}):
    pass


class CreateUser(Endpoint):
    """Makes an account for a person with an email and a password."""

    route = "POST /api/v2/users"
    by = admin
    takes = {
        "email": User.email,
        "password": User.password,
        "connection": Field(str, one_of=("Username-Password-Authentication",)),
    }
    added: AddUser.Outcome = From(AddUser)
    source = "https://auth0.com/docs/api/management/v2/users/post-users"

    def result(self) -> UserCreated | EmailTaken:
        match self.added:
            case EmailInUse():
                return EmailTaken()
            case UserAdded():
                return UserCreated(user_id=User.user_id, email=User.email)
            case _:
                assert_never(self.added)
