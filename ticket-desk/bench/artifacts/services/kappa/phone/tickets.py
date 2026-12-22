from __future__ import annotations

from ostler.servicebook import Call, GoesTo, Interaction, Part, Screen, Shows
from services.kappa.phone.home import Home
from services.kappa.phone.sign_in import Welcome
from services.kappa.phone.tabs import Tabs
from services.kappa.shared.actors import customer
from services.zeta.mobile_gateway.assets import ListMyAssets
from services.zeta.mobile_gateway.notifications import ListNotifications
from services.zeta.mobile_gateway.tickets import FileTicket, ListTickets, ReadTicket, SuggestArticles


class MyTickets(Screen):
    """Lists the tickets of the person, the latest change first."""

    by = customer
    frame = Tabs
    reads = (Call(ListTickets),)
    title = Part("heading", "My tickets")
    order = Part("button", "Show oldest first")
    ticket = Part("button", "{title}, {status}, {category}")
    new = Part("button", "New ticket")
    source = "lib/features/tickets/screens/ticket_list_screen.dart::TicketListScreen"

    def result(self) -> Shows | GoesTo:
        if self.actor != customer:
            return GoesTo(Welcome)
        return Shows(self.title, self.order, self.ticket, self.new)


class NewTicket(Screen):
    """Asks what is wrong."""

    by = customer
    frame = None
    reads = (Call(ListMyAssets), Call(ListNotifications))
    back = Part("button", "Back")
    heading = Part("heading", "New ticket")
    title = Part("textbox", "Title")
    suggestions = Part("heading", "These articles may help")
    article = Part("button", "{article} {topic}")
    description = Part("textbox", "Description")
    no_title = Part("text", "Enter a title")
    no_description = Part("text", "Describe the problem")
    category_header = Part("heading", "Category")
    hardware = Part("button", "Hardware")
    software = Part("button", "Software")
    access = Part("button", "Access")
    network = Part("button", "Network")
    other = Part("button", "Other")
    priority_header = Part("heading", "Priority")
    low = Part("radio", "Low")
    normal = Part("radio", "Normal")
    device_header = Part("heading", "Device (optional)")
    device = Part("button", "{model} ({tag})")
    attachments = Part("heading", "Attachments")
    photo = Part("button", "Add a photo")
    camera = Part("button", "Take a photo")
    gallery = Part("button", "Choose from gallery")
    outside = Part("button", "Scrim")
    send = Part("button", "Open ticket")
    source = "lib/features/tickets/screens/new_ticket_screen.dart::NewTicketScreen"

    def result(self) -> Shows | GoesTo:
        if self.actor != customer:
            return GoesTo(Welcome)
        return Shows(self.back, self.heading, self.title, self.description, self.category_header, self.hardware,
                     self.software, self.access, self.network, self.other, self.priority_header, self.low, self.normal,
                     self.device_header, self.device, self.attachments, self.photo, self.send)


class TicketPage(Screen):
    """Shows one ticket, and what IT said about it."""

    by = customer
    frame = None
    reads = (Call(ReadTicket), Call(ListNotifications))
    back = Part("button", "Back")
    heading = Part("heading", "Ticket")
    told = Part("text", "{told}")
    attachments = Part("heading", "Attachments")
    reply = Part("textbox", "Write a reply")
    send = Part("button", "Send reply")
    source = "lib/features/tickets/screens/ticket_detail_screen.dart::TicketDetailScreen"

    def result(self) -> Shows | GoesTo:
        if self.actor != customer:
            return GoesTo(Welcome)
        return Shows(self.back, self.heading, self.told, self.attachments, self.reply, self.send)


class OpenMyTickets(Interaction):
    """Opens the tickets from their tab."""

    on = Home
    touches = (Tabs.tickets,)
    source = "lib/features/shell/screens/main_shell.dart::MainShell"

    def result(self) -> GoesTo:
        return GoesTo(MyTickets)


class StartTicket(Interaction):
    """Opens the form of a new ticket."""

    on = MyTickets
    touches = (MyTickets.new,)
    source = "lib/features/tickets/screens/ticket_list_screen.dart::TicketListScreen"

    def result(self) -> GoesTo:
        return GoesTo(NewTicket)


FORM = (NewTicket.back, NewTicket.heading, NewTicket.title, NewTicket.description, NewTicket.category_header,
        NewTicket.hardware, NewTicket.software, NewTicket.access, NewTicket.network, NewTicket.other,
        NewTicket.priority_header, NewTicket.low, NewTicket.normal, NewTicket.device_header, NewTicket.device,
        NewTicket.attachments, NewTicket.photo, NewTicket.send)
FOUND = (NewTicket.suggestions, NewTicket.article)


class SendNothing(Interaction):
    """Sends the form with nothing typed."""

    on = NewTicket
    touches = (NewTicket.send,)
    source = "lib/features/tickets/screens/new_ticket_screen.dart::NewTicketScreen"

    def result(self) -> Shows:
        return Shows(*FORM, NewTicket.no_title, NewTicket.no_description)


class NameProblem(Interaction):
    """Types a title, and the app looks for articles on it."""

    on = NewTicket
    touches = (NewTicket.title,)
    sends = Call(SuggestArticles)
    source = "lib/state/tickets/new_ticket_view_model.dart::NewTicketViewModel"

    def result(self) -> Shows:
        return Shows(*FORM, *FOUND, NewTicket.no_description)


class DescribeProblem(Interaction):
    """Types what happens."""

    on = NewTicket
    touches = (NewTicket.description,)
    source = "lib/state/tickets/new_ticket_view_model.dart::NewTicketViewModel"

    def result(self) -> Shows:
        return Shows(*FORM, *FOUND)


class OpenPhotoChoice(Interaction):
    """Asks where the photo comes from."""

    on = NewTicket
    touches = (NewTicket.photo,)
    source = "lib/features/tickets/screens/new_ticket_screen.dart::NewTicketScreen"

    def result(self) -> Shows:
        return Shows(NewTicket.camera, NewTicket.gallery, NewTicket.outside)


class ClosePhotoChoice(Interaction):
    """Goes on without a photo."""

    on = NewTicket
    touches = (NewTicket.outside,)
    source = "lib/features/tickets/screens/new_ticket_screen.dart::NewTicketScreen"

    def result(self) -> Shows:
        return Shows(*FORM, *FOUND)


class SendTicket(Interaction):
    """Sends the form."""

    on = NewTicket
    touches = (NewTicket.send,)
    sends = Call(FileTicket)
    source = "lib/features/tickets/screens/new_ticket_screen.dart::NewTicketScreen"

    def result(self) -> GoesTo:
        return GoesTo(TicketPage)


class LeaveTicket(Interaction):
    """Goes back to the tickets."""

    on = TicketPage
    touches = (TicketPage.back,)
    source = "lib/features/tickets/screens/ticket_detail_screen.dart::TicketDetailScreen"

    def result(self) -> GoesTo:
        return GoesTo(MyTickets)


class GoHome(Interaction):
    """Goes to the first tab."""

    on = MyTickets
    touches = (Tabs.home,)
    source = "lib/features/shell/screens/main_shell.dart::MainShell"

    def result(self) -> GoesTo:
        return GoesTo(Home)
