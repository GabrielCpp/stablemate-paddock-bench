from __future__ import annotations

from typing import Literal, assert_never

from ostler.servicebook import Call, From, GoesTo, Interaction, Part, Screen, Shows, Unreachable
from services.kappa.phone.home import Home
from services.kappa.phone.sign_in import Welcome
from services.kappa.phone.tabs import NOTICES, Tabs
from services.kappa.shared.actors import customer
from services.zeta.mobile_gateway.answers import ForgedToken, NoCredentials, NotAllowed, NotFound, NotNow
from services.zeta.mobile_gateway.assets import ListMyAssets, MyDevices
from services.zeta.mobile_gateway.conversation import OpenAgainTicket, ReplyBlank, ReplyKept, SendReply
from services.zeta.mobile_gateway.files import FinishUpload, PromiseUpload, UploadDone
from services.zeta.mobile_gateway.model.shelf import Attachment
from services.zeta.mobile_gateway.tickets import FileTicket, ListTickets, ReadTicket, SuggestArticles, Tickets, TicketShown
from services.zeta.ticket.model.tickets import Ticket


class MyTickets(Screen):
    """Lists the tickets of the person, the latest change first."""

    by = customer
    frame = Tabs
    read: Literal["shown", "failed"] = From(
        ListTickets, Unreachable, collapse={"shown": (Tickets,), "failed": (NoCredentials, ForgedToken, Unreachable)},
        code="lib/state/tickets/ticket_list_view_model.dart::TicketListViewModel")
    title = Part("heading", "My tickets")
    order = Part("button", "Show oldest first")
    ticket = Part("button", "{title}, {status}, {category}")
    new = Part("button", "New ticket")
    failure = Part("text", "Could not load: {reason}")
    retry = Part("button", "Retry")
    source = "lib/features/tickets/screens/ticket_list_screen.dart::TicketListScreen"

    def result(self) -> Shows | GoesTo:
        if self.actor != customer:
            return GoesTo(Welcome)
        match self.read:
            case "shown":
                return Shows(self.title, self.order, self.ticket, self.new)
            case "failed":
                return Shows(self.title, self.new, self.failure, self.retry)
            case _:
                assert_never(self.read)


class NewTicket(Screen):
    """Asks what is wrong."""

    by = customer
    frame = None
    reads = (
        From(ListMyAssets, Unreachable, collapse={"asked": (MyDevices, NoCredentials, ForgedToken, Unreachable)}),
        NOTICES,
    )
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
    picked = Part("text", "{photo} Ready")
    unsent = Part("text", "{photo} Upload failed")
    remove = Part("button", "Remove")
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
    reads = (NOTICES,)
    read: Literal["shown", "failed"] = From(
        ReadTicket, Unreachable, sends={"ticket_id": Ticket.id},
        collapse={"shown": (TicketShown,), "failed": (NotFound, NotAllowed, NoCredentials, ForgedToken, Unreachable)},
        code="lib/state/tickets/ticket_detail_view_model.dart::TicketDetailViewModel")
    back = Part("button", "Back")
    heading = Part("heading", "Ticket")
    told = Part("text", "{told}")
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
                return Shows(self.back, self.heading, self.told, self.attachments, self.comments, self.reply,
                             self.send)
            case "failed":
                return Shows(self.back, self.heading, self.failure, self.retry)
            case _:
                assert_never(self.read)


class TicketWithPhoto(Screen):
    """Shows a ticket sent with a photo."""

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
    attachments = Part("heading", "Attachments")
    photo = Part("button", "{file} {size:number} B")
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
                return Shows(self.back, self.heading, self.told, self.attachments, self.photo, self.comments,
                             self.reply, self.send)
            case "failed":
                return Shows(self.back, self.heading, self.failure, self.retry)
            case _:
                assert_never(self.read)


class WaitingTicket(Screen):
    """Shows a ticket that waits for an answer of the person."""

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
    waiting = Part("text", "Waiting for you {category} {number}")
    service = Part("text", "Service level {deadlines} Timer paused while we wait for you")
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
                return Shows(self.back, self.heading, self.told, self.waiting, self.service,
                             self.attachments, self.comments, self.reply, self.send)
            case "failed":
                return Shows(self.back, self.heading, self.failure, self.retry)
            case _:
                assert_never(self.read)


class ResolvedTicket(Screen):
    """Shows a ticket IT called done, which the person may open again."""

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
    resolved = Part("text", "Resolved {category} {number}")
    reopen = Part("button", "Reopen ticket")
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
                return Shows(self.back, self.heading, self.told, self.resolved, self.attachments, self.reopen,
                             self.comments, self.reply, self.send)
            case "failed":
                return Shows(self.back, self.heading, self.failure, self.retry)
            case _:
                assert_never(self.read)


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


class ChoosePhoto(Interaction):
    """Picks a photo of the phone, which the app sends to IT at once."""

    on = NewTicket
    touches = (NewTicket.gallery,)
    sends = Call(PromiseUpload)
    finished: Literal["done", "failed"] = From(
        FinishUpload, sends={"attachment_id": Attachment.id},
        collapse={"done": (UploadDone,), "failed": (NotNow, NotFound, NoCredentials, ForgedToken)},
        code="lib/state/tickets/new_ticket_view_model.dart::NewTicketViewModel")
    source = "lib/state/tickets/attachment_uploader.dart::AttachmentUploader"

    def result(self) -> Shows:
        match self.finished:
            case "done":
                return Shows(*FORM, *FOUND, NewTicket.picked, NewTicket.remove)
            case "failed":
                return Shows(*FORM, *FOUND, NewTicket.unsent, NewTicket.remove)
            case _:
                assert_never(self.finished)


class SendTicket(Interaction):
    """Sends the form."""

    on = NewTicket
    touches = (NewTicket.send,)
    sends = Call(FileTicket)
    source = "lib/features/tickets/screens/new_ticket_screen.dart::NewTicketScreen"

    def result(self) -> GoesTo:
        return GoesTo(TicketPage)


class SendTicketWithPhoto(Interaction):
    """Sends the form with the photo that is ready."""

    on = NewTicket
    touches = (NewTicket.send,)
    sends = Call(FileTicket)
    source = "lib/features/tickets/screens/new_ticket_screen.dart::NewTicketScreen"

    def result(self) -> GoesTo:
        return GoesTo(TicketWithPhoto)


PAGE = (TicketPage.back, TicketPage.heading, TicketPage.told, TicketPage.attachments, TicketPage.comments,
        TicketPage.reply, TicketPage.send)


class LeaveTicket(Interaction):
    """Goes back to the tickets."""

    on = TicketPage
    touches = (TicketPage.back,)
    source = "lib/features/tickets/screens/ticket_detail_screen.dart::TicketDetailScreen"

    def result(self) -> GoesTo:
        return GoesTo(MyTickets)


class LeaveTicketWithPhoto(Interaction):
    """Goes back to the tickets."""

    on = TicketWithPhoto
    touches = (TicketWithPhoto.back,)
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


class OpenTicket(Interaction):
    """Opens one ticket from its card."""

    on = MyTickets
    touches = (MyTickets.ticket,)
    source = "lib/features/tickets/screens/ticket_list_screen.dart::TicketListScreen"

    def result(self) -> GoesTo:
        return GoesTo(TicketPage)


class ShowTickets(Interaction):
    """Taps the tab that is already open."""

    on = MyTickets
    touches = (Tabs.tickets,)
    source = "lib/features/shell/screens/main_shell.dart::MainShell"

    def result(self) -> GoesTo:
        return GoesTo(MyTickets)


class OpenWaitingTicket(Interaction):
    """Opens a ticket that waits for an answer."""

    on = MyTickets
    touches = (MyTickets.ticket,)
    source = "lib/features/tickets/screens/ticket_list_screen.dart::TicketListScreen"

    def result(self) -> GoesTo:
        return GoesTo(WaitingTicket)


class OpenResolvedTicket(Interaction):
    """Opens a ticket IT called done."""

    on = MyTickets
    touches = (MyTickets.ticket,)
    source = "lib/features/tickets/screens/ticket_list_screen.dart::TicketListScreen"

    def result(self) -> GoesTo:
        return GoesTo(ResolvedTicket)


class AnswerQuestion(Interaction):
    """Answers what IT asked, and the ticket stops waiting."""

    on = WaitingTicket
    touches = (WaitingTicket.reply, WaitingTicket.send)
    sends = Call(SendReply)
    source = "lib/features/tickets/widgets/comment_composer.dart::CommentComposer"

    def result(self) -> GoesTo:
        return GoesTo(TicketPage)


class WriteReply(Interaction):
    """Sends a reply. One that does not go through stays in its box."""

    on = TicketPage
    touches = (TicketPage.reply, TicketPage.send)
    sent: Literal["kept", "failed"] = From(
        SendReply, Unreachable, sends={"ticket_id": Ticket.id},
        collapse={"kept": (ReplyKept,),
                  "failed": (ReplyBlank, NotFound, NotAllowed, NotNow, NoCredentials, ForgedToken, Unreachable)},
        code="lib/state/tickets/ticket_detail_store.dart::TicketDetailStore")
    wrong = Part("text", "Something went wrong: {reason}")
    source = "lib/features/tickets/widgets/comment_composer.dart::CommentComposer"

    def result(self) -> Shows:
        match self.sent:
            case "kept":
                return Shows(*PAGE)
            case "failed":
                return Shows(*PAGE, self.wrong)
            case _:
                assert_never(self.sent)


class SendAgain(Interaction):
    """Sends the words that stayed in the box."""

    on = TicketPage
    touches = (TicketPage.send,)
    sends = Call(SendReply)
    source = "lib/features/tickets/widgets/comment_composer.dart::CommentComposer"

    def result(self) -> Shows:
        return Shows(*PAGE)


class RetryTicket(Interaction):
    """Asks for the ticket again after it did not load."""

    on = TicketPage
    touches = (TicketPage.retry,)
    source = "lib/features/tickets/screens/ticket_detail_screen.dart::TicketDetailScreen"

    def result(self) -> GoesTo:
        return GoesTo(TicketPage)


class ReopenTicket(Interaction):
    """Opens a resolved ticket again."""

    on = ResolvedTicket
    touches = (ResolvedTicket.reopen,)
    sends = Call(OpenAgainTicket)
    source = "lib/features/tickets/widgets/reopen_button.dart::ReopenButton"

    def result(self) -> GoesTo:
        return GoesTo(TicketPage)
