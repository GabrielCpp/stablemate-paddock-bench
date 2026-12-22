from __future__ import annotations

from typing import Literal, assert_never

from ostler.servicebook import Call, From, GoesTo, Interaction, Part, Press, Screen, Shows, Unreachable
from services.kappa.phone.home import Home
from services.kappa.phone.sign_in import Welcome
from services.kappa.phone.tabs import NOTICES
from services.kappa.shared.actors import customer
from services.zeta.mobile_gateway.answers import ForgedToken, NoCredentials
from services.zeta.mobile_gateway.settings import KeepSettings, ReadSettings, SettingsShown


class SettingsPage(Screen):
    """Says how the person wants to be told, in which language and in which time zone."""

    by = customer
    frame = None
    reads = (NOTICES,)
    read: Literal["shown", "failed"] = From(
        ReadSettings, Unreachable,
        collapse={"shown": (SettingsShown,), "failed": (NoCredentials, ForgedToken, Unreachable)},
        code="lib/state/settings/settings_view_model.dart::SettingsViewModel")
    back = Part("button", "Back")
    title = Part("heading", "Settings")
    notifications = Part("heading", "Notifications")
    always = Part("text", "In-app notifications are always on.")
    kind = Part("text", "{kind}")
    push = Part("checkbox", "Push", inside=kind)
    text = Part("checkbox", "Text", inside=kind)
    in_app = Part("checkbox", "In app", inside=kind)
    language = Part("textbox", "Language")
    zone = Part("textbox", "Time zone")
    sign_out = Part("button", "Sign out")
    failure = Part("text", "Could not load: {reason}")
    retry = Part("button", "Retry")
    source = "lib/features/settings/screens/settings_screen.dart::SettingsScreen"

    def result(self) -> Shows | GoesTo:
        if self.actor != customer:
            return GoesTo(Welcome)
        match self.read:
            case "shown":
                return Shows(self.back, self.title, self.notifications, self.always, self.kind, self.push, self.text,
                             self.in_app, self.language, self.zone, self.sign_out, disabled=(self.in_app,))
            case "failed":
                return Shows(self.back, self.title, self.failure, self.retry)
            case _:
                assert_never(self.read)


SHOWN = (SettingsPage.back, SettingsPage.title, SettingsPage.notifications, SettingsPage.always, SettingsPage.kind,
         SettingsPage.push, SettingsPage.text, SettingsPage.in_app, SettingsPage.language, SettingsPage.zone,
         SettingsPage.sign_out)


class OpenSettings(Interaction):
    """Opens the settings."""

    on = Home
    touches = (Home.settings,)
    source = "lib/features/home/screens/home_screen.dart::HomeScreen"

    def result(self) -> GoesTo:
        return GoesTo(SettingsPage)


class ChooseText(Interaction):
    """Says whether a new comment sends a text message."""

    on = SettingsPage
    touches = (SettingsPage.text,)
    sends = Call(KeepSettings)
    source = "lib/state/settings/settings_view_model.dart::SettingsViewModel"

    def result(self) -> Shows:
        return Shows(*SHOWN, disabled=(SettingsPage.in_app,))


class NameLanguage(Interaction):
    """Types a language and confirms it on the keyboard."""

    on = SettingsPage
    touches = (SettingsPage.language, Press("Enter"))
    sends = Call(KeepSettings)
    source = "lib/state/settings/settings_view_model.dart::SettingsViewModel"

    def result(self) -> Shows:
        return Shows(*SHOWN, disabled=(SettingsPage.in_app,))


class LeaveSettings(Interaction):
    """Goes back to Home."""

    on = SettingsPage
    touches = (SettingsPage.back,)
    source = "lib/features/settings/screens/settings_screen.dart::SettingsScreen"

    def result(self) -> GoesTo:
        return GoesTo(Home)


class SignOut(Interaction):
    """Ends the session on this phone."""

    on = SettingsPage
    touches = (SettingsPage.sign_out,)
    source = "lib/state/settings/settings_view_model.dart::SettingsViewModel"

    def result(self) -> GoesTo:
        return GoesTo(Welcome)
