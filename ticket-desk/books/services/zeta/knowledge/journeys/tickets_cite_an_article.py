from datetime import date

from ostler.book import Journey

from ..endpoints import CreateArticle, GetArticle, ListArticleTickets, PublishArticle
from ..fixtures import article, opened, recited
from ..model.cast import ALEX, CASEY, MORGAN
from ..outside import ATicketChangesItsArticles, ATicketCitesArticles


class TicketsCiteAnArticle(Journey):
    """Alex publishes an article on printer jams and drafts one on the print spooler. Casey opens a ticket citing
    the jam article, and the article counts it. A second ticket cites both. Then Morgan moves the first ticket from
    the jam article to the spooler one: the jam article is down to one ticket and the spooler article lists both.
    Casey, a customer, cannot see which tickets cite an article."""

    def steps(self, today: date):
        jam = article("tk", title="Clear a paper jam", body="Open the front tray and pull the sheet out slowly.")
        spool = article("tk", title="Restart the print spooler", category="software", body="Restart the spooler service, then print again.")
        yield CreateArticle(jam, by=ALEX)
        yield PublishArticle(jam, by=ALEX)
        yield CreateArticle(spool, by=ALEX)
        yield ATicketCitesArticles(opened("TD-TK-1", jam))
        yield GetArticle(jam, by=CASEY)
        yield ListArticleTickets(jam, by=MORGAN)
        yield ATicketCitesArticles(opened("TD-TK-2", jam, spool))
        yield ListArticleTickets(jam, by=MORGAN)
        yield ATicketChangesItsArticles(recited("TD-TK-1", (jam,), spool))
        yield GetArticle(jam, by=MORGAN)
        yield ListArticleTickets(spool, by=MORGAN)
        yield ListArticleTickets(spool, by=CASEY)
