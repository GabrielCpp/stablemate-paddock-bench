from ostler.servicebook import Call, Frame, Part, Shows
from services.zeta.mobile_gateway.notifications import ListNotifications, RegisterDevice


class Tabs(Frame):
    """The five tabs, under every screen they open."""

    reads = (Call(ListNotifications), Call(RegisterDevice))
    home = Part("button", "Home Tab 1 of 5")
    tickets = Part("button", "Tickets Tab 2 of 5")
    help = Part("button", "Help Tab 3 of 5")
    devices = Part("button", "Devices Tab 4 of 5")
    inbox = Part("button", "Inbox Tab 5 of 5")
    source = "lib/features/shell/screens/main_shell.dart::MainShell"

    def result(self) -> Shows:
        return Shows(self.home, self.tickets, self.help, self.devices, self.inbox)
