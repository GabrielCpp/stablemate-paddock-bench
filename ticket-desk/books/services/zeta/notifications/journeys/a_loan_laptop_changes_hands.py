from datetime import date

from ostler.book import Journey

from ..endpoints import ListNotifications
from ..fixtures import handed, page
from ..model.cast import DANA
from ..outside import AnAssetChangesHands


class ALoanLaptopChangesHands(Journey):
    """The admin hands Dana a loan laptop, and Dana hears it is hers, in the app only. Dana then takes a headset from
    the shelf herself, and hears nothing of it."""

    def steps(self, today: date):
        yield AnAssetChangesHands(handed("AS-8601", "Loan laptop", to="dana", by="admin"))
        yield AnAssetChangesHands(handed("AS-8602", "Headset", to="dana", by="dana"))
        yield ListNotifications(page(), by=DANA)
