from __future__ import annotations

from typing import Literal, assert_never

from ostler.servicebook import Call, From, GoesTo, Interaction, Part, Screen, Shows, Unreachable
from services.kappa.phone.home import Devices, Home
from services.kappa.phone.sign_in import Welcome
from services.kappa.phone.tabs import NOTICES, Tabs
from services.kappa.phone.tickets import MyTickets
from services.kappa.shared.actors import customer
from services.zeta.mobile_gateway.answers import ForgedToken, NoCredentials, NotAllowed, NotFound
from services.zeta.mobile_gateway.assets import ReportProblem
from services.zeta.mobile_gateway.tickets import ReadTicket, TicketShown
from services.zeta.ticket.model.tickets import Ticket


class ReportForm(Screen):
    """Asks what is wrong with one device."""

    by = customer
    frame = None
    reads = (NOTICES,)
    back = Part("button", "Back")
    heading = Part("heading", "Report a problem")
    title = Part("textbox", "What is wrong?")
    description = Part("textbox", "Description")
    no_title = Part("text", "Enter a title")
    no_description = Part("text", "Describe the problem")
    send = Part("button", "Send report")
    source = "lib/features/devices/screens/report_problem_screen.dart::ReportProblemScreen"

    def result(self) -> Shows | GoesTo:
        if self.actor != customer:
            return GoesTo(Welcome)
        return Shows(self.back, self.heading, self.title, self.description, self.send)


FORM = (ReportForm.back, ReportForm.heading, ReportForm.title, ReportForm.description, ReportForm.send)


class OpenDevices(Interaction):
    """Opens the devices from their tab."""

    on = Home
    touches = (Tabs.devices,)
    source = "lib/features/shell/screens/main_shell.dart::MainShell"

    def result(self) -> GoesTo:
        return GoesTo(Devices)


class StartReport(Interaction):
    """Opens the report of one device."""

    on = Devices
    touches = (Devices.report,)
    source = "lib/features/devices/screens/devices_screen.dart::DevicesScreen"

    def result(self) -> GoesTo:
        return GoesTo(ReportForm)


class SendUndescribed(Interaction):
    """Sends a report that says nothing of what happens."""

    on = ReportForm
    touches = (ReportForm.title, ReportForm.send)
    source = "lib/state/devices/report_problem_view_model.dart::ReportProblemViewModel"

    def result(self) -> Shows:
        return Shows(*FORM, ReportForm.no_description)


class ReportedTicket(Screen):
    """Shows the ticket a report opened, with the device it is about."""

    by = customer
    frame = None
    reads = (NOTICES,)
    read: Literal["shown", "failed"] = From(
        ReadTicket, Unreachable, sends={"ticket_id": Ticket.id},
        collapse={"shown": (TicketShown,), "failed": (NotFound, NotAllowed, NoCredentials, ForgedToken, Unreachable)},
        code="lib/state/tickets/ticket_detail_view_model.dart::TicketDetailViewModel")
    back = Part("button", "Back")
    heading = Part("heading", "Ticket")
    told = Part("text", "{told}")
    devices = Part("heading", "Devices")
    attachments = Part("heading", "Attachments")
    comments = Part("heading", "Comments")
    reply = Part("textbox", "Write a reply")
    send = Part("button", "Send reply")
    failure = Part("text", "Could not load: {reason}")
    retry = Part("button", "Retry")
    source = "lib/features/tickets/screens/ticket_detail_screen.dart::TicketDetailScreen"

    def result(self) -> Shows | GoesTo:
        if self.actor != customer:
            return GoesTo(Welcome)
        match self.read:
            case "shown":
                return Shows(self.back, self.heading, self.told, self.devices, self.attachments, self.comments,
                             self.reply, self.send)
            case "failed":
                return Shows(self.back, self.heading, self.failure, self.retry)
            case _:
                assert_never(self.read)


class SendReport(Interaction):
    """Sends the report, which opens a ticket on the device."""

    on = ReportForm
    touches = (ReportForm.description, ReportForm.send)
    sends = Call(ReportProblem)
    source = "lib/features/devices/screens/report_problem_screen.dart::ReportProblemScreen"

    def result(self) -> GoesTo:
        return GoesTo(ReportedTicket)


class OpenTicketsFromDevices(Interaction):
    """Goes from the devices to the tickets."""

    on = Devices
    touches = (Tabs.tickets,)
    source = "lib/features/shell/screens/main_shell.dart::MainShell"

    def result(self) -> GoesTo:
        return GoesTo(MyTickets)


class LeaveReport(Interaction):
    """Goes back from the ticket of a report to the devices."""

    on = ReportedTicket
    touches = (ReportedTicket.back,)
    source = "lib/features/tickets/screens/ticket_detail_screen.dart::TicketDetailScreen"

    def result(self) -> GoesTo:
        return GoesTo(Devices)
