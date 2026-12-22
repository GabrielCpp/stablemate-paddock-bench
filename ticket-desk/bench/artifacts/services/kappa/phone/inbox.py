from __future__ import annotations

from typing import Literal, assert_never

from ostler.servicebook import Call, From, GoesTo, Interaction, Over, Part, Screen, Shows, Unreachable
from services.kappa.phone.home import Home
from services.kappa.phone.sign_in import Welcome
from services.kappa.phone.tabs import Tabs
from services.kappa.phone.tickets import TicketPage
from services.kappa.shared.actors import customer
from services.zeta.mobile_gateway.answers import ForgedToken, NoCredentials
from services.zeta.mobile_gateway.notifications import Inbox, ListNotifications, MarkAllRead, MarkRead


class InboxPage(Screen):
    """Lists what happened to the tickets of the person, the newest first."""

    by = customer
    frame = Tabs
    read: Literal["shown", "failed"] = From(
        ListNotifications, Unreachable,
        collapse={"shown": (Inbox,), "failed": (NoCredentials, ForgedToken, Unreachable)},
        code="lib/state/inbox/inbox_view_model.dart::InboxViewModel")
    title = Part("heading", "Inbox")
    order = Part("button", "Show oldest first")
    all_read = Part("button", "Mark all read")
    news = Part("button", "{subject} {words} {when}")
    failure = Part("text", "Could not load: {reason}")
    retry = Part("button", "Retry")
    source = "lib/features/inbox/screens/inbox_screen.dart::InboxScreen"

    def result(self) -> Shows | GoesTo:
        if self.actor != customer:
            return GoesTo(Welcome)
        match self.read:
            case "shown":
                return Shows(self.title, self.order, self.news)
            case "failed":
                return Shows(self.title, self.failure, self.retry)
            case _:
                assert_never(self.read)


class NewsPage(Screen):
    """Shows an inbox that holds an entry nobody has read."""

    by = customer
    frame = Tabs
    title = Part("heading", "Inbox")
    order = Part("button", "Show oldest first")
    all_read = Part("button", "Mark all read")
    news = Part("button", "{subject} {words} {when}")
    source = "lib/features/inbox/screens/inbox_screen.dart::InboxScreen"

    def result(self) -> Shows | GoesTo:
        if self.actor != customer:
            return GoesTo(Welcome)
        return Shows(self.title, self.order, self.all_read, self.news)


class OpenInbox(Interaction):
    """Opens the inbox, which holds news, from its tab."""

    on = Home
    touches = (Tabs.inbox,)
    source = "lib/features/shell/screens/main_shell.dart::MainShell"

    def result(self) -> GoesTo:
        return GoesTo(NewsPage)


class OpenEntry(Interaction):
    """Opens the ticket an entry is about, and marks the entry read."""

    on = NewsPage
    touches = (NewsPage.news,)
    sends = Call(MarkRead)
    source = "lib/features/inbox/screens/inbox_screen.dart::InboxScreen"

    def result(self) -> GoesTo:
        return GoesTo(TicketPage)


class BackToInbox(Interaction):
    """Goes back from the ticket to the inbox."""

    on = TicketPage
    touches = (TicketPage.back,)
    source = "lib/features/tickets/screens/ticket_detail_screen.dart::TicketDetailScreen"

    def result(self) -> GoesTo:
        return GoesTo(InboxPage)


class MarkAll(Interaction):
    """Marks every entry read."""

    on = NewsPage
    touches = (NewsPage.all_read,)
    sends = Call(MarkAllRead)
    source = "lib/state/inbox/inbox_view_model.dart::InboxViewModel"

    def result(self) -> GoesTo:
        return GoesTo(InboxPage)


class HomeFromInbox(Interaction):
    """Goes from the inbox to the first tab."""

    on = InboxPage
    touches = (Tabs.home,)
    source = "lib/features/shell/screens/main_shell.dart::MainShell"

    def result(self) -> GoesTo:
        return GoesTo(Home)


class HomeWithNews(Screen):
    """Lays a banner over Home for some seconds, with what has just happened."""

    by = customer
    frame = Tabs
    banner = Part("button", "{subject}: {words}")
    dismiss = Part("button", "Dismiss")
    source = "lib/features/notifications/widgets/notification_banner_host.dart::NotificationBannerHost"

    def result(self) -> Shows | GoesTo:
        if self.actor != customer:
            return GoesTo(Welcome)
        return Shows(self.banner, self.dismiss, Home.title, layout=[Over(self.banner, Home.title)])


class OpenBanner(Interaction):
    """Opens the ticket a banner is about."""

    on = HomeWithNews
    touches = (HomeWithNews.banner,)
    source = "lib/state/notifications/notification_banner_view_model.dart::NotificationBannerViewModel"

    def result(self) -> GoesTo:
        return GoesTo(TicketPage)
