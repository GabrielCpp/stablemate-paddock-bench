from datetime import date

from ..endpoints import CreateAsset
from ..fixtures import laptop, monitor
from ..model.cast import ALEX
from ostler.book import Journey


class ATagNamesOneAsset(Journey):
    """Alex brings in a laptop tagged JR-TWIN. A second asset under the same tag is refused,
    and so is one under the tag in lower case. A new asset needs a tag and a kind, and its
    model, notes and place each hold at most 500 bytes."""

    def steps(self, today: date):
        yield CreateAsset(laptop("JR-TWIN"), by=ALEX)
        yield CreateAsset(monitor("JR-TWIN"), by=ALEX)
        yield CreateAsset(monitor("jr-twin"), by=ALEX)
        yield CreateAsset(monitor(""), by=ALEX)
        yield CreateAsset(monitor("JR-NO-KIND", kind=None), by=ALEX)
        yield CreateAsset(monitor("JR-LONG", notes="n" * 501), by=ALEX)
