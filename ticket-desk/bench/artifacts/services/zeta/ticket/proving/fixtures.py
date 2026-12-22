from ostler.servicebook import fixture, unique, until
from services.third_party.company_sign_in.actors import agent, customer
from services.zeta.ticket.model.tickets import Ticket


def stamped(answer) -> bool:
    """Whether the deadlines of a new ticket are on it."""
    return bool(answer.ticket.get("sla", {}).get("resolutionDue"))


def held(answer) -> bool:
    """Whether the deadlines of a ticket wait for its customer."""
    return bool(answer.ticket.get("sla", {}).get("paused"))


def running(answer) -> bool:
    """Whether the deadlines of a ticket no longer wait for its customer."""
    return not held(answer)


@fixture(Ticket)
def an_open_ticket():
    """A new ticket, once its deadlines are on it."""
    from services.zeta.ticket.handling import GetTicket
    from services.zeta.ticket.tickets import CreateTicket, TicketOpened

    opened = yield CreateTicket.by(
        customer, expect=TicketOpened, title=unique("Lost badge {}"), description="It fell off somewhere",
        category="TICKET_CATEGORY_ACCESS")
    yield until(GetTicket.by(customer, ticket_id=opened.id), stamped, within="20 seconds")
    return opened


@fixture(Ticket)
def a_waiting_ticket():
    """A ticket that waits for an answer, once its deadlines wait too."""
    from services.zeta.ticket.handling import GetTicket, MoveTicket

    opened = yield an_open_ticket()
    yield until(
        MoveTicket.by(agent, ticket_id=opened.id, to_status="TICKET_STATUS_IN_PROGRESS"),
        lambda answer: answer.made, within="10 seconds")
    moved = yield until(
        MoveTicket.by(agent, ticket_id=opened.id, to_status="TICKET_STATUS_PENDING_CUSTOMER", comment="Which floor were you on?"),
        lambda answer: answer.made, within="10 seconds")
    yield until(GetTicket.by(customer, ticket_id=opened.id), held, within="20 seconds")
    return moved


@fixture(Ticket)
def a_ticket_in_progress():
    """A ticket IT works on again after a question, once its deadlines run."""
    from services.zeta.ticket.handling import GetTicket, MoveTicket

    waiting = yield a_waiting_ticket()
    moved = yield until(
        MoveTicket.by(agent, ticket_id=waiting.id, to_status="TICKET_STATUS_IN_PROGRESS"),
        lambda answer: answer.made, within="10 seconds")
    yield until(GetTicket.by(customer, ticket_id=waiting.id), running, within="20 seconds")
    return moved


@fixture(Ticket)
def a_resolved_ticket():
    """A ticket IT has solved, once its deadlines no longer wait."""
    from services.zeta.ticket.handling import GetTicket, MoveTicket

    waiting = yield a_waiting_ticket()
    moved = yield until(
        MoveTicket.by(agent, ticket_id=waiting.id, to_status="TICKET_STATUS_RESOLVED"),
        lambda answer: answer.made, within="10 seconds")
    yield until(GetTicket.by(customer, ticket_id=waiting.id), running, within="20 seconds")
    return moved


@fixture(Ticket)
def a_closed_ticket():
    from services.zeta.ticket.handling import MoveTicket

    opened = yield a_resolved_ticket()
    moved = yield until(
        MoveTicket.by(agent, ticket_id=opened.id, to_status="TICKET_STATUS_CLOSED"),
        lambda answer: answer.made, within="10 seconds")
    return moved
