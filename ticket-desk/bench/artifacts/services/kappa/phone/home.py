from __future__ import annotations

from ostler.servicebook import Call, GoesTo, Interaction, Part, Screen, Shows
from services.kappa.phone.sign_in import Welcome
from services.kappa.phone.tabs import Tabs
from services.kappa.shared.actors import customer
from services.zeta.mobile_gateway.assets import ListMyAssets
from services.zeta.mobile_gateway.home import GetHome


class Home(Screen):
    """Says where things stand: the open tickets, the counts and the newest articles."""

    by = customer
    frame = Tabs
    reads = (Call(GetHome),)
    title = Part("text", "Ticket Desk")
    settings = Part("button", "Settings")
    hello = Part("heading", "Hello, {person}")
    open_count = Part("button", "Open tickets: {open:number}")
    unread_count = Part("button", "Unread: {unread:number}")
    device_count = Part("button", "My devices: {devices:number}")
    open_header = Part("heading", "Open tickets")
    ticket = Part("button", "{title}, {status}, {category}")
    news_header = Part("heading", "New in the help centre")
    article = Part("button", "{article} {topic}")
    source = "lib/features/home/screens/home_screen.dart::HomeScreen"

    def result(self) -> Shows | GoesTo:
        if self.actor != customer:
            return GoesTo(Welcome)
        return Shows(self.title, self.settings, self.hello, self.open_count, self.unread_count, self.device_count,
                     self.open_header, self.ticket, self.news_header, self.article)


class Devices(Screen):
    """Lists the devices the company lent the person."""

    by = customer
    frame = Tabs
    reads = (Call(ListMyAssets),)
    title = Part("heading", "My devices")
    device = Part("text", "{model} {tag} · {kind} · {location} Warranty until {date}")
    report = Part("button", "Report a problem", inside=device)
    source = "lib/features/devices/screens/devices_screen.dart::DevicesScreen"

    def result(self) -> Shows | GoesTo:
        if self.actor != customer:
            return GoesTo(Welcome)
        return Shows(self.title, self.device, self.report)


class CountDevices(Interaction):
    """Opens the devices from their count."""

    on = Home
    touches = (Home.device_count,)
    source = "lib/features/home/screens/home_screen.dart::_CountCard"

    def result(self) -> GoesTo:
        return GoesTo(Devices)
