from ostler.book import Action, Field, Rule
from ...model.records import User

class EmailTaken(Rule):
    """A person with this email already has an account."""
    message = "The user already exists."
    source = "https://auth0.com/docs/api/management/v2/users/post-users"
    def broken(self, records, asked) -> bool:
        return bool(records.all(User, email=asked.email))

class AddUser(Action):
    """Makes the account of a person."""
    takes = {"email": User.email, "password": User.password,
             "connection": Field(str, one_of=("Username-Password-Authentication",))}
    rules = (EmailTaken,)
    source = "https://auth0.com/docs/api/management/v2/users/post-users"
    def change(self, records, asked):
        return records.add(User, email=asked.email, password=asked.password)
