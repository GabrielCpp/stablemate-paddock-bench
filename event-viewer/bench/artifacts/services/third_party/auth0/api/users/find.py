from ostler.servicebook import Answer, Endpoint, Listed
from services.third_party.auth0.model.actors import admin
from services.third_party.auth0.model.records import User


class AccountsFound(Answer, code=200, shape=Listed({"user_id": User.user_id, "email": User.email})):
    pass


class FindUser(Endpoint):
    """Finds the account of an email."""

    route = "GET /api/v2/users-by-email?email={email}"
    by = admin
    takes = {"email": User.email}
    source = "https://auth0.com/docs/api/management/v2/users-by-email/get-users-by-email"

    def result(self) -> AccountsFound:
        return AccountsFound()
