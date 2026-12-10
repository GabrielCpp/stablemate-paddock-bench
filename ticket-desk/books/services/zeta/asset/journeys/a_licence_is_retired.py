from datetime import date

from ..endpoints import (AssignAsset, CreateAsset, GetAsset, ListAssetHistory, MarkInRepair, RetireAsset, UnassignAsset,
                         UpdateAsset)
from ..fixtures import handed_to, licence, retired_for, under_ticket
from ..model.cast import ADMIN, ALEX, DANA
from ostler.book import Journey


class ALicenceIsRetired(Journey):
    """Dana holds an office suite seat. The admin retires it because the seat was cancelled:
    Dana lets go of it, the reason replaces its notes, and Dana can no longer read it. A retired
    asset stays retired: it cannot be retired again, corrected, handed out, taken back or sent
    to repair. Its history keeps who retired it."""

    def steps(self, today: date):
        seat = licence("JR-RETIRE", location="Cloud tenant", notes="Renews yearly")
        yield CreateAsset(seat, by=ALEX)
        yield AssignAsset(handed_to(seat, "dana"), by=ALEX)
        yield RetireAsset(retired_for(seat, "Seat cancelled"), by=ADMIN)
        yield GetAsset(seat, by=DANA)
        yield RetireAsset(retired_for(seat, "Again"), by=ADMIN)
        yield UpdateAsset(seat.but(notes="Reopened"), by=ALEX)
        yield AssignAsset(handed_to(seat, "casey"), by=ALEX)
        yield UnassignAsset(seat, by=ALEX)
        yield MarkInRepair(under_ticket(seat, "TD-3"), by=ALEX)
        yield ListAssetHistory(seat, by=ALEX)
