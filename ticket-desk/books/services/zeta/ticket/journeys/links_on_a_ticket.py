from datetime import date

from ostler.book import Journey

from ..endpoints import CreateTicket, GetTicket, LinkArticle, LinkAsset, UnlinkAsset
from ..fixtures import article, asset, target, ticket, with_assets
from ..model.cast import ALEX, BLAIR, CASEY
from ..model.rules import UNKNOWN_ASSET


class LinksOnATicket(Journey):
    """Casey's monitor flickers, and she attaches a photo she uploaded. Alex links her monitor and dock to the ticket, the dock only once however often he
    links it, and the article on second monitors. He takes the dock off again. The asset service must know an asset
    before it is linked, an article needs an id, and only the desk links anything. A ticket cannot be opened naming an
    asset that does not exist."""

    def steps(self, today: date):
        screen = with_assets("AS-6", title="Monitor flickers", attachment_ids=("AT-1",))
        yield CreateTicket(screen, by=CASEY)
        yield LinkAsset(asset(screen, "AS-10"), by=ALEX)
        yield LinkAsset(asset(screen, "AS-10"), by=BLAIR)
        yield LinkArticle(article(screen, "KB-4"), by=ALEX)
        yield LinkArticle(article(screen, "KB-4"), by=ALEX)
        yield UnlinkAsset(asset(screen, "AS-10"), by=ALEX)
        yield GetTicket(target(screen), by=CASEY)
        yield LinkAsset(asset(screen, "AS-999"), by=ALEX)
        yield LinkArticle(article(screen, ""), by=ALEX)
        yield LinkAsset(asset(screen, "AS-10"), by=CASEY)
        yield UnlinkAsset(asset(screen, "AS-6"), by=CASEY)
        yield LinkArticle(article(screen, "KB-1"), by=CASEY)
        yield CreateTicket(with_assets("AS-6", UNKNOWN_ASSET, title="Two monitors flicker"), by=CASEY)
