from ostler.servicebook import Journey, clear
from services.kappa.phone.help import LeaveArticle, OpenArticle, OpenHelp, SayHelpful, SearchHelp, SearchInVain
from services.kappa.phone.home import Home
from services.kappa.phone.proving.fixtures import helpful_count
from services.kappa.phone.tickets import (
    AnswerQuestion, ClosePhotoChoice, DescribeProblem, LeaveTicket, NameProblem, OpenMyTickets, OpenPhotoChoice, OpenTicket,
    OpenWaitingTicket, SendTicket, StartTicket,
)
from services.kappa.shared.actors import customer
from services.zeta.ticket.proving.fixtures import a_waiting_ticket


class AnAnswerPutsTheTicketBackToWork(Journey):
    """Somebody answers what IT asked, and finds their answer on the ticket when they open it again."""

    def steps(self):
        waiting = yield a_waiting_ticket()
        yield clear("phone")
        yield Home.by(customer)
        yield OpenMyTickets.by(customer)
        yield OpenWaitingTicket.by(customer, title=waiting.title, status="Waiting for you", category="Access")
        yield AnswerQuestion.by(customer, reply="The third floor")
        yield LeaveTicket.by(customer)
        again = yield OpenTicket.by(customer, title=waiting.title, status="In progress", category="Access")
        said = again.seen.text.split("Comments")[1].split("Which floor were you on?")[1]
        assert "You" in said
        assert "The third floor" in said


class AnArticleCountsAPersonOnce(Journey):
    """Somebody looks for an article, says that it helped, and cannot say so twice."""

    def steps(self):
        yield clear("phone")
        yield Home.by(customer)
        yield OpenHelp.by(customer)
        nothing = yield SearchInVain.by(customer, search="zzzz")
        assert nothing.seen.has("text", "No articles found.")
        yield SearchHelp.by(customer, search="reset your password")
        read = yield OpenArticle.by(customer, article="Reset your password", topic="Access")
        thanked = yield SayHelpful.by(customer)
        assert thanked.seen.has("text", "Thanks for the feedback.")
        assert helpful_count(thanked) == helpful_count(read) + 1
        yield LeaveArticle.by(customer)
        yield OpenArticle.by(customer, article="Reset your password", topic="Access")
        refused = yield SayHelpful.by(customer)
        told = refused.seen.text
        assert "Something went wrong" in told
        assert helpful_count(refused) == helpful_count(thanked)


class ATicketGoesOnWithoutAPhoto(Journey):
    """Somebody thinks better of a photo, and sends what they typed without one."""

    def steps(self):
        yield clear("phone")
        yield Home.by(customer)
        yield OpenMyTickets.by(customer)
        yield StartTicket.by(customer)
        yield NameProblem.by(customer, title="Printer jams again")
        yield DescribeProblem.by(customer, description="It stops at page 5")
        yield OpenPhotoChoice.by(customer)
        form = yield ClosePhotoChoice.by(customer)
        assert form.seen.value("textbox", "Title") == "Printer jams again"
        assert form.seen.value("textbox", "Description") == "It stops at page 5"
        ticket = yield SendTicket.by(customer)
        assert ticket.seen.has("heading", "Ticket")
        told = ticket.seen.text
        assert "Printer jams again" in told
        assert "Received" in told
