from datetime import date

from ostler.book import Journey

from ..endpoints.audit import ListAuditEvents
from ..fixtures import Query, asset_changed, by_actor, moment, profile_changed, unique
from ..model.cast import ADMIN
from ..outside import AssetChangeHeard, UserChangeHeard


class OnePersonsTrailAcrossTheDesk(Journey):
    """Morgan changed a user's team ten days ago, changed the same user's phone two days ago and moved a monitor an hour
    later. Ada follows Morgan's trail: all of it at any age, then only the asset changes, then only the user changes,
    then only what lies in a window. Asked by the user's id alone, without its kind, the log reads the last seven days
    only, so the change of ten days ago shows only once the window reaches back to it."""

    def steps(self, today: date):
        morgan = unique("morgan")
        user = unique("user")
        monitor = unique("monitor")
        yield UserChangeHeard(profile_changed(user, morgan, moment(today, -10, 9), "team_id", "network", "workplace"))
        yield UserChangeHeard(profile_changed(user, morgan, moment(today, -2, 9), "phone", "+15550100001", "+15550100011"))
        yield AssetChangeHeard(asset_changed(monitor, morgan, moment(today, -2, 10), "location", "Store", "Desk 4"))
        yield ListAuditEvents(by_actor(morgan), by=ADMIN)
        yield ListAuditEvents(by_actor(morgan, action="asset.updated"), by=ADMIN)
        yield ListAuditEvents(by_actor(morgan, object_kind="user"), by=ADMIN)
        yield ListAuditEvents(by_actor(morgan, from_=moment(today, -3, 0), to=moment(today, -2, 9, 30)), by=ADMIN)
        yield ListAuditEvents(Query(object_id=user), by=ADMIN)
        yield ListAuditEvents(Query(object_id=user, from_=moment(today, -12, 0)), by=ADMIN)
