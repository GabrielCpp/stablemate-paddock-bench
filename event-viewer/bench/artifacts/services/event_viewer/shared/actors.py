from ostler.servicebook import Actor, secret
from services.third_party.auth0.api.tokens.operation import SignInWithPassword
from services.third_party.auth0.api.users.fixtures import new_user

reader = Actor("reader", about="Somebody of the company who signed in to look at its events.",
               made_by=new_user, signs_in=SignInWithPassword,
               told={"client_id": "event-viewer-login", "client_secret": secret("login"),
                     "audience": "event-viewer-api"})
colleague = Actor("colleague", about="Somebody of the company who signed in before the key was replaced, and still holds that proof.",
                  made_by=new_user, signs_in=SignInWithPassword, told=reader.told)
visitor = Actor("visitor", about="Somebody of the company who signed in to another of its programs, not to the viewer.",
                made_by=new_user, signs_in=SignInWithPassword, told={**reader.told, "audience": "another-api"})
bus = Actor("bus", about="The company bus, which tells what happens in every service.")
operator = Actor("operator", about="Somebody with a terminal and the company's AWS rights, who runs the programs.")
