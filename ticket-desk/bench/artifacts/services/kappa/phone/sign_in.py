from ostler.servicebook import GoesTo, Interaction, Part, Screen, Shows
from services.third_party.company_sign_in.tokens import ExchangeCode


class Welcome(Screen):
    """Asks a person to sign in with the account of their company."""

    title = Part("heading", "Sign in")
    hint = Part("text", "Continue with your company account.")
    enter = Part("button", "Sign in with company account")
    source = "lib/auth/sign_in_screen.dart::SignInScreen"

    def result(self) -> Shows:
        return Shows(self.title, self.hint, self.enter)


class PickAccount(Screen):
    """The company's page, which asks who the person is."""

    title = Part("heading", "Sign in")
    hint = Part("text", "Pick an account.")
    person = Part("button", "{name} ({email}, {role})")
    source = "lib/auth/identity_provider.dart::AppAuthIdentityProvider"

    def result(self) -> Shows:
        return Shows(self.title, self.hint, self.person)


class Enter(Interaction):
    """Opens the company's page in the browser."""

    on = Welcome
    touches = (Welcome.enter,)
    source = "lib/auth/sign_in_screen.dart::SignInScreen"

    def result(self) -> GoesTo:
        return GoesTo(PickAccount)


class Pick(Interaction):
    """Comes back to the app as the person picked."""

    on = PickAccount
    touches = (PickAccount.person,)
    sends = ExchangeCode
    source = "lib/auth/identity_provider.dart::AppAuthIdentityProvider"

    def result(self) -> GoesTo:
        from services.kappa.phone.home import Home
        return GoesTo(Home)
