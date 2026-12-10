from datetime import date

from ..endpoints import AssignAsset, CreateAsset, ListAssets, SearchAssets
from ..fixtures import at, handed_to, laptop, licence, looking_for, next_page
from ..model.cast import ALEX
from ..model.records import ASSIGNED, IN_STOCK
from ostler.book import Journey


class TheInventoryIsReadAPageAtATime(Journey):
    """Alex stocks two laptops on shelf 12 and keeps a licence elsewhere. Asked one asset a page,
    the shelf lists the first laptop and a token, and the token leads to the second and last
    page. Alex then narrows the shelf by kind, by status and by holder once one laptop goes to
    Casey. He finds that laptop by its tag, and both laptops by the serial of their batch, one
    a page."""

    def steps(self, today: date):
        first = laptop("JR-SHELF-A", location="Shelf 12", serial="SN-SHELF")
        second = laptop("JR-SHELF-B", location="Shelf 12", serial="SN-SHELF")
        seat = licence("JR-SEAT", location="Cloud tenant")
        yield CreateAsset(first, by=ALEX)
        yield CreateAsset(second, by=ALEX)
        yield CreateAsset(seat, by=ALEX)
        shelf = at("Shelf 12")
        yield ListAssets(next_page(shelf, 1, 0), by=ALEX)
        yield ListAssets(next_page(shelf, 1, 1), by=ALEX)
        yield ListAssets(at("Shelf 12", kind="ASSET_KIND_LAPTOP"), by=ALEX)
        yield AssignAsset(handed_to(second, "casey"), by=ALEX)
        yield ListAssets(at("Shelf 12", status=IN_STOCK), by=ALEX)
        yield ListAssets(at("Shelf 12", status=ASSIGNED, holder_id="casey"), by=ALEX)
        yield SearchAssets(looking_for("JR-SHELF-B"), by=ALEX)
        serial = looking_for("SN-SHELF")
        yield SearchAssets(next_page(serial, 1, 0), by=ALEX)
        yield SearchAssets(next_page(serial, 1, 1), by=ALEX)
