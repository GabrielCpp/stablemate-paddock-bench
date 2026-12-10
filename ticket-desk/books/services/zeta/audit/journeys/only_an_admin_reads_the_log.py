from datetime import date

from ostler.book import Journey

from ..endpoints.audit import GetAuditEvent, ListAuditEvents
from ..fixtures import EventKey, asset_changed, moment, of_object, unique
from ..model.cast import ADMIN, ALEX, CASEY
from ..outside import AssetChangeHeard


class OnlyAnAdminReadsTheLog(Journey):
    """Blair moves a laptop to the second floor. Alex, an agent, asks for the laptop's history and is turned away;
    Casey, a customer, asks for the move itself and is turned away; a caller with no token is let in neither to the history nor to the move. Ada, the
    admin, reads the move."""

    def steps(self, today: date):
        laptop = unique("laptop")
        moved = asset_changed(laptop, "blair", moment(today, -1, 8), "location", "Floor 1", "Floor 2")
        yield AssetChangeHeard(moved)
        key = EventKey(object_kind="asset", object_id=laptop, event_id=moved.id)
        yield ListAuditEvents(of_object("asset", laptop), by=ALEX)
        yield GetAuditEvent(key, by=CASEY)
        yield ListAuditEvents(of_object("asset", laptop), by=None)
        yield GetAuditEvent(key, by=None)
        yield GetAuditEvent(key, by=ADMIN)
