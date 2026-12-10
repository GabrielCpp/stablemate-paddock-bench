from datetime import date

from ostler.book import Journey

from ..endpoints import CreateArticle, ListArticles, PublishArticle, RateArticle, SearchArticles, UpdateArticle
from ..fixtures import Edit, Listing, Query, Vote, article, page_after
from ..model.cast import ALEX, CASEY


class PagingThroughATopic(Journey):
    """Alex writes three articles on printers and reads them back a page of one at a time, newest first, following
    the token to the last page, which carries none. A search pages the same three by id, two at a time. Then the list
    moves with the work: the article Alex edits comes first, and the one he publishes after it comes first in turn,
    while a customer's vote moves nothing."""

    def steps(self, today: date):
        jam = article("pg", title="Clear a paper jam", category="hardware", body="Open the front tray and pull the sheet out slowly.")
        queue = article("pg", title="Empty a stuck print queue", category="software", body="Cancel every job, then restart the spooler.")
        toner = article("pg", title="Replace the toner", category="hardware", body="Shake the new cartridge before you slide it in.")
        yield CreateArticle(jam, by=ALEX)
        yield CreateArticle(queue, by=ALEX)
        yield CreateArticle(toner, by=ALEX)
        yield ListArticles(Listing(tag="pg", page_size=1), by=ALEX)
        yield ListArticles(Listing(tag="pg", page_size=1, page_token=page_after(1)), by=ALEX)
        yield ListArticles(Listing(tag="pg", page_size=1, page_token=page_after(2)), by=ALEX)
        yield SearchArticles(Query(query="pg", page_size=2), by=ALEX)
        yield SearchArticles(Query(query="pg", page_size=2, page_token=page_after(2)), by=ALEX)
        yield ListArticles(Listing(tag="pg", category="hardware"), by=ALEX)
        yield UpdateArticle(Edit(jam, body="Open the front tray, then pull the sheet out slowly with both hands."), by=ALEX)
        yield ListArticles(Listing(tag="pg"), by=ALEX)
        yield PublishArticle(queue, by=ALEX)
        yield RateArticle(Vote(queue, True), by=CASEY)
        yield ListArticles(Listing(tag="pg"), by=ALEX)
        yield ListArticles(Listing(tag="pg"), by=CASEY)
