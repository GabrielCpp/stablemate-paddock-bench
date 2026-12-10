from datetime import date

from ostler.book import Journey

from ..endpoints import ArchiveArticle, CreateArticle, GetArticle, ListArticles, PublishArticle, RateArticle, SearchArticles, UpdateArticle
from ..fixtures import Edit, Listing, Query, Vote, article
from ..model.cast import ALEX, CASEY, DANA, MORGAN
from ..model.records import PUBLISHED


class AnArticleFromDraftToArchive(Journey):
    """Alex drafts an article on reaching the office VPN. Casey cannot open it or find it while it is a draft. Morgan
    sharpens its body and Alex publishes it. Now Casey reads it, finds it, and says it helped; a second vote from
    Casey is refused, and Dana says it did not help. When the VPN client is replaced Alex archives it: Casey no longer
    sees it, nobody can edit it or vote on it, until Alex publishes it again."""

    def steps(self, today: date):
        vpn = article("da", title="Connect to the office VPN", category="network",
                      body="Install the VPN client, sign in with your company account and pick the nearest gateway.")
        yield CreateArticle(vpn, by=ALEX)
        yield GetArticle(vpn, by=CASEY)
        yield SearchArticles(Query(query="da"), by=CASEY)
        yield ListArticles(Listing(tag="da"), by=ALEX)
        yield UpdateArticle(Edit(vpn, body="Install the VPN client, sign in with your company account and pick the gateway nearest to you."), by=MORGAN)
        yield PublishArticle(vpn, by=ALEX)
        yield GetArticle(vpn, by=CASEY)
        yield SearchArticles(Query(query="da"), by=CASEY)
        yield RateArticle(Vote(vpn, True), by=CASEY)
        yield RateArticle(Vote(vpn, False), by=CASEY)
        yield RateArticle(Vote(vpn, False), by=DANA)
        yield ArchiveArticle(vpn, by=ALEX)
        yield GetArticle(vpn, by=CASEY)
        yield ListArticles(Listing(tag="da"), by=CASEY)
        yield UpdateArticle(Edit(vpn, title="Connect to the new VPN"), by=ALEX)
        yield RateArticle(Vote(vpn, True), by=MORGAN)
        yield PublishArticle(vpn, by=ALEX)
        yield ListArticles(Listing(tag="da", status=PUBLISHED), by=CASEY)
