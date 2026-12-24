from ostler.servicebook import Journey
from services.third_party.company_sign_in.actors import colleague, customer
from services.zeta.mobile_gateway.conversation import ReplyKept, SendReply
from services.zeta.mobile_gateway.tickets import ListTickets, ReadTicket, Tickets, TicketShown
from services.zeta.mobile_gateway.assets import ProblemReported, ReportProblem
from services.zeta.mobile_gateway.home import GetHome, HomeOf
from services.zeta.mobile_gateway.notifications import Inbox, ListNotifications
from services.zeta.mobile_gateway.proving.fixtures import a_lent_device
from services.zeta.mobile_gateway.settings import KeepSettings, ReadSettings, SettingsShown
from services.zeta.mobile_gateway.answers import NotNow
from services.zeta.mobile_gateway.articles import ArticlesFound, SearchArticles
from services.zeta.mobile_gateway.conversation import OpenAgainTicket
from services.zeta.mobile_gateway.tickets import SuggestArticles, Suggested
from services.zeta.ticket.proving.fixtures import a_closed_ticket, a_waiting_ticket, an_open_ticket


class ATicketShowsOnItsOwnersPhoneAlone(Journey):
    """Somebody who opened a ticket finds it on their phone, and a colleague does not find it on theirs."""

    def steps(self):
        opened = yield an_open_ticket()
        mine = yield ListTickets.by(customer, expect=Tickets)
        assert opened.id in [each["id"] for each in mine.tickets]
        theirs = yield ListTickets.by(colleague, expect=Tickets)
        assert opened.id not in [each["id"] for each in theirs.tickets]


class AReplyIsOnTheTicketAfterwards(Journey):
    """What somebody replies is on the ticket the next time they read it, once and as their own."""

    def steps(self):
        opened = yield an_open_ticket()
        yield SendReply.by(customer, ticket_id=opened.id, body="It was in my other bag", expect=ReplyKept)
        read = yield ReadTicket.by(customer, ticket_id=opened.id, expect=TicketShown)
        assert [each["mine"] for each in read.comments if each["body"] == "It was in my other bag"] == [True]


class TheHomeCountsWhatTheInboxCounts(Journey):
    """The home and the inbox say the same number of unread notifications."""

    def steps(self):
        yield a_waiting_ticket()
        yield a_waiting_ticket()
        inbox = yield ListNotifications.by(customer, page_size=100, expect=Inbox)
        home = yield GetHome.by(customer, expect=HomeOf)
        assert inbox.unreadCount > 1
        assert home.unreadCount == inbox.unreadCount


class AClosedTicketOffersNoReopen(Journey):
    """The phone does not offer to reopen a closed ticket."""

    def steps(self):
        closed = yield a_closed_ticket()
        read = yield ReadTicket.by(customer, ticket_id=closed.id, expect=TicketShown)
        assert read.canReopen is False
        yield OpenAgainTicket.by(customer, ticket_id=closed.id, expect=NotNow)


class AReportedProblemNamesItsDevice(Journey):
    """The ticket of a device's problem shows that device."""

    def steps(self):
        lent = yield a_lent_device()
        filed = yield ReportProblem.by(customer, asset_id=lent["id"], description="It goes dark", expect=ProblemReported)
        read = yield ReadTicket.by(customer, ticket_id=filed.id, expect=TicketShown)
        assert [each["id"] for each in read.assets] == [lent["id"]]


class SettingsAreKeptAsSent(Journey):
    """What a person chose for push does not change what they chose for texts."""

    def steps(self):
        kept = yield KeepSettings.by(customer, expect=SettingsShown, settings={
            "channels": [{"kind": "ticket.comment", "push": True, "sms": False, "inApp": True}]})
        assert [(each["push"], each["sms"]) for each in kept.channels if each["kind"] == "ticket.comment"] == [(True, False)]
        read = yield ReadSettings.by(customer, expect=SettingsShown)
        assert [(each["push"], each["sms"]) for each in read.channels if each["kind"] == "ticket.comment"] == [(True, False)]


class NoDraftIsSuggested(Journey):
    """An article IT has not published is not suggested."""

    def steps(self):
        found = yield SuggestArticles.by(customer, title="wifi disconnecting", category="network", expect=Suggested)
        assert [each["title"] for each in found.articles if "Wi-Fi keeps" in each["title"]] == []
        listed = yield SearchArticles.by(customer, query="wifi", expect=ArticlesFound)
        assert [each["title"] for each in listed.articles if "Wi-Fi keeps" in each["title"]] == []
