from ostler.servicebook import From, Frame, Part, Shows, Unreachable
from services.zeta.mobile_gateway.answers import ForgedToken, NoCredentials
from services.zeta.mobile_gateway.notifications import DeviceKnown, Inbox, ListNotifications, RegisterDevice


NOTICES = From(ListNotifications, Unreachable, collapse={"asked": (Inbox, NoCredentials, ForgedToken, Unreachable)})


class Tabs(Frame):
    """The five tabs, under every screen they open."""

    reads = (
        NOTICES,
        From(RegisterDevice, Unreachable, sends={"platform": "android", "pushToken": "poll-<token>", "appVersion": "1.0.0"},
             collapse={"told": (DeviceKnown, NoCredentials, ForgedToken, Unreachable)}),
    )
    home = Part("button", "Home Tab 1 of 5")
    tickets = Part("button", "Tickets Tab 2 of 5")
    help = Part("button", "Help Tab 3 of 5")
    devices = Part("button", "Devices Tab 4 of 5")
    inbox = Part("button", "{inbox} Tab 5 of 5")
    source = "lib/features/shell/screens/main_shell.dart::MainShell"

    def result(self) -> Shows:
        return Shows(self.home, self.tickets, self.help, self.devices, self.inbox)
