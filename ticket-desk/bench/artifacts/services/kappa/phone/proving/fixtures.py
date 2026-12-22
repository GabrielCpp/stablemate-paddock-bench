from ostler.servicebook import fixture, unique, until
from services.kappa.shared.actors import agent, customer
from services.zeta.mobile_gateway.notifications import ListNotifications
from services.zeta.ticket.handling import AddComment
from services.zeta.ticket.model.tickets import Ticket
from services.zeta.ticket.proving.fixtures import an_open_ticket

JAM = bytes.fromhex(
    "89504e470d0a1a0a0000000d4948445200000040000000400802000000250be6890000004f4944415478daedcf410900"
    "000804b08b6308fb632c23f816062bb04cd76b1110101010101010101010101010101010101010101010101010101010"
    "101010101010101010101010101010101010b82cb384c10fe197b26b0000000049454e44ae426082")


@fixture(Ticket)
def a_comment_of_it(ticket=None):
    """What an agent has just said on a ticket, once the person's inbox holds the news of it."""
    if ticket is None:
        ticket = yield an_open_ticket()
    kept = yield until(
        AddComment.by(agent, ticket_id=ticket.id, body=unique("Is it the blue badge? {}")), lambda answer: answer.made,
        within="10 seconds")
    yield until(ListNotifications.by(customer), lambda answer: kept.body in answer.text, within="20 seconds")
    return kept.body


def open_tickets(home) -> int:
    """The number Home gives of the tickets still open."""
    return int(home.seen.text.split("Open tickets: ")[1].split()[0])


def helpful_count(article) -> int:
    """How many people an article helped, as its page says."""
    return int(article.seen.text.split(" found this helpful")[0].split()[-1])
