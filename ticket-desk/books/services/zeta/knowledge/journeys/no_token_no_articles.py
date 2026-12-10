from datetime import date

from ostler.book import Journey

from ..endpoints import (ArchiveArticle, CreateArticle, GetArticle, ListArticleTickets, ListArticles, PublishArticle,
                         RateArticle, SearchArticles, SuggestArticles, UpdateArticle)
from ..fixtures import Edit, Listing, Query, Suggestion, Vote, article
from ..model.cast import ALEX


class NoTokenNoArticles(Journey):
    """Alex publishes an article on a jammed stapler. A caller who shows no token is turned away from every call
    before the service reads anything: it cannot draft, edit, publish or archive, read, list, search or be
    suggested articles, vote, or see which tickets cite one. The article is as Alex left it."""

    def steps(self, today: date):
        stapler = article("nt", title="Free a jammed stapler", category="other", body="Open the magazine and pull the bent staple out.")
        yield CreateArticle(stapler, by=ALEX)
        yield PublishArticle(stapler, by=ALEX)
        yield CreateArticle(article("nt"), by=None)
        yield UpdateArticle(Edit(stapler, title="Anything"), by=None)
        yield PublishArticle(stapler, by=None)
        yield ArchiveArticle(stapler, by=None)
        yield GetArticle(stapler, by=None)
        yield ListArticles(Listing(tag="nt"), by=None)
        yield SearchArticles(Query(query="nt"), by=None)
        yield SuggestArticles(Suggestion(title="nt"), by=None)
        yield RateArticle(Vote(stapler, True), by=None)
        yield ListArticleTickets(stapler, by=None)
        yield GetArticle(stapler, by=ALEX)
