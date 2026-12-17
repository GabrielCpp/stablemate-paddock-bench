from ostler.book import fixture, secret, unique
from ...model.actors import admin
from ...model.records import User
from .operation import CreateUser

@fixture(User)
def new_user(email=unique("person-{}@example.com"), password=secret()):
    """A person who can sign in."""
    return (yield CreateUser.by(admin, email=email, password=password))
