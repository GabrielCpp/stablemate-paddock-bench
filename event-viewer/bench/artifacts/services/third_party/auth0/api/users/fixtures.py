from ostler.servicebook import fixture, secret, unique
from services.third_party.auth0.api.users.operation import CreateUser
from services.third_party.auth0.model.actors import admin
from services.third_party.auth0.model.records import User


@fixture(User)
def new_user(email=unique("person-{}@example.com"), password=secret()):
    """A person who can sign in."""
    return (yield CreateUser.by(admin, email=email, password=password))
