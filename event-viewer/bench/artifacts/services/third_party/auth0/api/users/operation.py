from ostler.book import Answer, Endpoint, Listed
from ...model.actors import admin
from ...model.records import User
from .action import AddUser, EmailTaken

class CreateUser(Endpoint):
    """Makes an account for a person with an email and a password."""
    route = "POST /api/v2/users"
    by = admin
    does = AddUser
    answers = (Answer(201, {"user_id": User.user_id, "email": User.email}),
               Answer(409, refuses=EmailTaken))
    source = "https://auth0.com/docs/api/management/v2/users/post-users"

class FindUser(Endpoint):
    """Finds the account of an email."""
    route = "GET /api/v2/users-by-email?email={email}"
    by = admin
    takes = {"email": User.email}
    answers = (Answer(200, Listed({"user_id": User.user_id, "email": User.email})),)
    source = "https://auth0.com/docs/api/management/v2/users-by-email/get-users-by-email"
