from ostler.book import Actor, secret
from .vendors import auth0

reader = Actor("reader", about="Somebody of the company who signed in to look at its events.",
               made_by=auth0.new_user, signs_in=auth0.SignInWithPassword,
               told={"client_id": "event-viewer-login", "client_secret": secret("login"),
                     "audience": "event-viewer-api"})
bus = Actor("bus", about="The company bus, which tells what happens in every service.")
operator = Actor("operator", about="Somebody with a terminal and the company's AWS rights, who runs the programs.")
