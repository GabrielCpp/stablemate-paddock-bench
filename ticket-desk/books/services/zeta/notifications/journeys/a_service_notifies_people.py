from datetime import date

from ostler.book import Journey

from ..endpoints import ListUnread, SendNotification
from ..fixtures import about_asset, about_ticket, notify, page
from ..model.cast import CASEY, DANA, SERVICE, STRANGER
from ..outside import AServiceAsks


class AServiceNotifiesPeople(Journey):
    """Only a service may send a notification: Dana is turned away, and so are a caller with no token and one with a
    forged token. The service itself must name a recipient and give a title. A service then tells Dana and Casey their
    loan laptops are ready; the service is not told of its own request and a blank recipient is skipped, and since the
    kind is the desk's own, it reaches them in the app only. A status notice about Casey's ticket reaches her by push
    and SMS as well."""

    def steps(self, today: date):
        laptop = about_asset(notify(("dana", "casey", "svc", ""), "Your loan laptop is ready", kind="desk.pickup",
                                    body="Pick it up at the IT desk."), "AS-8801")
        yield SendNotification(notify(("casey",), "Lunch?"), by=DANA)
        yield SendNotification(notify(("casey",), "Lunch?"), by=None)
        yield SendNotification(notify(("casey",), "Lunch?"), by=STRANGER)
        yield SendNotification(notify(("casey",), ""), by=SERVICE)
        yield SendNotification(notify((), "Nobody to tell"), by=SERVICE)
        yield SendNotification(notify(("dana",), "Desk closes early on Friday"), by=SERVICE)
        yield AServiceAsks(laptop)
        yield ListUnread(page(), by=DANA)
        yield AServiceAsks(about_ticket(notify(("casey",), "TD-8802 is waiting on you", kind="ticket.status",
                                               body="Please confirm the fix."), "TD-8802"))
        yield ListUnread(page(), by=CASEY)
