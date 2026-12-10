from datetime import date

from ostler.book import Journey

from ..endpoints import AssignTicket, CreateTicket, GetTicket, ListHistory, ListMyTickets, ListTickets
from ..fixtures import Mine, Query, assign, for_customer, paging, raised, target, ticket
from ..model.cast import ADMIN, ALEX, CASEY, DANA, MORGAN
from ..model.records import CRITICAL, IN_PROGRESS, NETWORK


class AnAgentOpensAnUrgentTicketForACustomer(Journey):
    """Dana phones the desk: the VPN is down before her quarter close. Alex opens a critical ticket on her behalf, so it
    starts in progress, his and his team's. Dana finds it among her own and reads it, with Alex named as the person on
    it. Morgan hands it to Blair, who brings the network team, and then routes it to the workplace team. An agent may
    open a ticket for a customer the user service knows, and a normal one opened for Dana starts open and nobody's;
    the queue under the tag then shows the newest of the two, a page of one with another page after it.
    Opening one for yourself is not opening it for someone else, and Ada the admin opens a high one for herself."""

    def steps(self, today: date):
        vpn = for_customer("dana", title="VPN drops before quarter close", category=NETWORK, priority=CRITICAL, tags=("vpn",))
        yield CreateTicket(vpn, by=ALEX)
        yield ListMyTickets(Mine(page_size=5), by=DANA)
        yield GetTicket(target(vpn), by=DANA)
        yield ListTickets(Query(tag="vpn", customer_id="dana", statuses=(IN_PROGRESS,)), by=MORGAN)
        yield AssignTicket(assign(vpn, "blair"), by=MORGAN)
        yield AssignTicket(assign(vpn, team="workplace"), by=MORGAN)
        yield GetTicket(target(vpn), by=DANA)
        yield ListHistory(paging(vpn), by=MORGAN)
        yield CreateTicket(for_customer("nobody-by-this-name"), by=ALEX)
        yield CreateTicket(for_customer("dana", title="Second screen flickers", tags=("vpn",)), by=MORGAN)
        yield ListTickets(Query(tag="vpn", page_size=1), by=MORGAN)
        yield CreateTicket(for_customer("alex", title="My own badge does not open the door"), by=ALEX)
        yield CreateTicket(raised(title="Admin console is slow"), by=ADMIN)
        yield AssignTicket(assign(vpn, "casey"), by=MORGAN)
        yield AssignTicket(assign(vpn, "nobody-by-this-name"), by=MORGAN)
        yield AssignTicket(assign(vpn), by=MORGAN)
        yield CreateTicket(ticket("Please look at my laptop", on_behalf_of="dana"), by=CASEY)
