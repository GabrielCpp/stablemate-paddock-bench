from datetime import date

from ostler.book import Journey

from ..endpoints import ArchiveArticle, CreateArticle, GetArticle, ListArticleTickets, ListArticles, PublishArticle, UpdateArticle
from ..fixtures import Edit, Listing, article
from ..model.cast import ADMIN, ALEX, CASEY, DANA


class CustomersReadButDoNotWrite(Journey):
    """Casey would like to add her own fix for a dead keyboard, and is told only agents manage articles. Alex drafts
    it instead. Casey cannot edit it, publish it, archive it or see which tickets cite it, and a caller with no token
    gets nothing at all. The admin publishes it, and Dana, another customer, can read it."""

    def steps(self, today: date):
        keys = article("cu", title="Revive a keyboard that stopped typing", category="hardware",
                       body="Unplug the receiver, wait ten seconds and plug it into another port.")
        yield CreateArticle(keys, by=CASEY)
        yield CreateArticle(keys, by=ALEX)
        yield UpdateArticle(Edit(keys, title="My keyboard fix"), by=CASEY)
        yield PublishArticle(keys, by=CASEY)
        yield ArchiveArticle(keys, by=DANA)
        yield ListArticleTickets(keys, by=CASEY)
        yield GetArticle(keys, by=None)
        yield ListArticles(Listing(tag="cu"), by=None)
        yield PublishArticle(keys, by=ADMIN)
        yield GetArticle(keys, by=DANA)
        yield ListArticles(Listing(tag="cu"), by=DANA)
