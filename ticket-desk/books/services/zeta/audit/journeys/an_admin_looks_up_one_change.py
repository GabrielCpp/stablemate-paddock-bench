from datetime import date

from ostler.book import Journey

from ..endpoints.audit import GetAuditEvent, ListAuditEvents
from ..fixtures import EventKey, moment, of_object, profile_changed, unique
from ..model.cast import ADMIN
from ..outside import UserChangeHeard


class AnAdminLooksUpOneChange(Journey):
    """Ada, the admin, looks at the history of Casey's profile and finds nothing in it. Alex changed Casey's phone
    number yesterday morning, and once the change is heard Ada finds it in Casey's history and opens it to see the
    number before and after."""

    def steps(self, today: date):
        casey = unique("casey")
        changed = profile_changed(casey, "alex", moment(today, -1, 9), "phone", "+15550100001", "+15550100021")
        yield ListAuditEvents(of_object("user", casey), by=ADMIN)
        yield UserChangeHeard(changed)
        yield ListAuditEvents(of_object("user", casey), by=ADMIN)
        yield GetAuditEvent(EventKey(object_kind="user", object_id=casey, event_id=changed.id), by=ADMIN)
