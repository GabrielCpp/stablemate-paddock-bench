from datetime import date

from ostler.book import Journey

from .endpoints import CreateArticle, GetArticle, ListArticleTickets
from .fixtures import article, opened
from .model.cast import ALEX, CASEY
from .outside import ATicketCitesArticles


class TheDeskAnswers(Journey):
    """What every other journey stands on, read before any of them runs. The standing accounts sign in, an agent's
    draft reads back for staff and stays hidden from a customer, and a ticket event reaches the links handler, so the
    article counts the ticket that cites it."""

    def steps(self, today: date):
        probe = article("hc", title="Health check: restart a frozen dock")
        yield CreateArticle(probe, by=ALEX)
        yield GetArticle(probe, by=ALEX)
        yield GetArticle(probe, by=CASEY)
        yield ATicketCitesArticles(opened("TD-HC-1", probe))
        yield ListArticleTickets(probe, by=ALEX)
