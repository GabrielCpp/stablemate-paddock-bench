from datetime import date

from ostler.book import Journey

from ..endpoints import ArchiveArticle, CreateArticle, PublishArticle, RateArticle, SuggestArticles
from ..fixtures import Suggestion, Vote, article
from ..model.cast import ALEX, CASEY, DANA


class SuggestionsForANewTicket(Journey):
    """While Casey writes a ticket, the desk suggests three articles. Alex has written five on the same trouble: two
    on hardware and one on the network published, one network draft and one hardware article archived. A ticket
    filed under hardware gets the two hardware articles first, then the network one, which two customers found
    helpful. Filed under network, the network article leads. When Dana says the first hardware article did not help,
    it falls behind the second. When Alex publishes the network draft, it takes the third place under network. The
    draft and the archived article are never suggested."""

    def steps(self, today: date):
        dock = article("sg", title="Restart a frozen dock", category="hardware")
        screen = article("sg", title="Wake a black second screen", category="hardware", body="Press the source button and reseat the cable.")
        vpn = article("sg", title="Reconnect the VPN", category="network", body="Sign out of the VPN client and sign in again.")
        wifi = article("sg", title="Rejoin the office Wi-Fi", category="network", body="Forget the network and join it again.")
        old = article("sg", title="Reset the old dock", category="hardware", body="This dock model is retired.")
        for each in (dock, screen, vpn, wifi, old):
            yield CreateArticle(each, by=ALEX)
        for each in (dock, screen, vpn, old):
            yield PublishArticle(each, by=ALEX)
        yield ArchiveArticle(old, by=ALEX)
        yield RateArticle(Vote(vpn, True), by=CASEY)
        yield RateArticle(Vote(vpn, True), by=DANA)
        yield SuggestArticles(Suggestion(title="sg", category="hardware"), by=CASEY)
        yield SuggestArticles(Suggestion(title="sg", category="network"), by=CASEY)
        yield RateArticle(Vote(dock, False), by=DANA)
        yield SuggestArticles(Suggestion(title="sg", category="hardware"), by=CASEY)
        yield PublishArticle(wifi, by=ALEX)
        yield SuggestArticles(Suggestion(title="sg", category="network"), by=ALEX)
