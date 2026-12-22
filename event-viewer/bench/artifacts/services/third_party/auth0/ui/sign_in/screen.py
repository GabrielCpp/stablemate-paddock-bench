from ostler.servicebook import Interaction, Part, Screen, Shows
from services.third_party.auth0.api.tokens.operation import SignInWithPassword


class SignInPage(Screen):
    """Asks a person who they are, then sends them back where they came from."""

    path = "/u/login"
    email = Part("textbox", "Email or username")
    password = Part("textbox", "Password")
    send = Part("button", "Continue")
    source = "https://auth0.com/docs/authenticate/login/auth0-universal-login"

    def result(self) -> Shows:
        return Shows(self.email, self.password, self.send)


class SignIn(Interaction):
    """Sends the email and the password."""

    on = SignInPage
    touches = (SignInPage.email, SignInPage.password, SignInPage.send)
    sends = SignInWithPassword
    source = "https://auth0.com/docs/authenticate/login/auth0-universal-login"

    def result(self) -> Shows:
        return Shows()
