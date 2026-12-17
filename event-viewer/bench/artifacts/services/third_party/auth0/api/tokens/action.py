from ostler.book import Action, Field, Rule
from ...model.records import User

class WrongPassword(Rule):
    """No account has this email and this password together."""
    message = "Wrong email or password."
    source = "https://auth0.com/docs/api/authentication/resource-owner-password-flow"
    def broken(self, records, asked) -> bool:
        return not records.all(User, email=asked.username, password=asked.password)

class ProvePerson(Action):
    """Gives a person the proof of who they are."""
    takes = {"grant_type": Field(str, one_of=("password",)), "username": User.email,
             "password": User.password}
    rules = (WrongPassword,)
    source = "https://auth0.com/docs/api/authentication/resource-owner-password-flow"
    def change(self, records, asked):
        return records
