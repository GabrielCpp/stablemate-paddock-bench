from datetime import date

from ostler.book import Journey

from .endpoints.audit import ListAuditEvents
from .fixtures import moment, of_object, profile_changed, unique
from .model.cast import ADMIN
from .outside import UserChangeHeard


class TheLogHearsTheBus(Journey):
    """What every other journey stands on: the admin can sign in, the bus takes an event, the ingest writes it and the
    service lists it. A user's phone changes yesterday and Ada finds the change in that user's history."""

    def steps(self, today: date):
        user = unique("health")
        yield UserChangeHeard(profile_changed(user, "admin", moment(today, -1, 9), "phone", "+15550100006", "+15550100016"))
        yield ListAuditEvents(of_object("user", user), by=ADMIN)
