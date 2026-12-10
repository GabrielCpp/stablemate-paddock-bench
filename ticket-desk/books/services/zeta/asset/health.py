from datetime import date

from ostler.book import Journey

from .endpoints import CreateAsset, GetAsset
from .fixtures import licence
from .model.cast import ALEX


class TheInventoryAnswers(Journey):
    """What every other journey stands on, read before any of them runs. Alex signs in at the
    identity provider, the asset service knows him as staff through the user service, and a
    licence he brings in can be read back."""

    def steps(self, today: date):
        probe = licence("HEALTH", location="Health check")
        yield CreateAsset(probe, by=ALEX)
        yield GetAsset(probe, by=ALEX)
