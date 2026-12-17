from ostler.book import Actor, secret
from .vendors import auth0

reader = Actor("reader", made_by=auth0.new_user, signs_in=auth0.SignInWithPassword,
               told={"client_id": "event-viewer-login", "client_secret": secret("login"),
                     "audience": "event-viewer-api"})
bus = Actor("bus")
operator = Actor("operator")
