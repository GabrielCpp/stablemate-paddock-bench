from datetime import date

from ostler.book import Journey

from ..endpoints.audit import ListAuditEvents
from ..fixtures import moment, of_object, page_after, profile_changed, unique
from ..model.cast import ADMIN
from ..outside import UserChangeHeard


class TheLogIsReadAPageAtATime(Journey):
    """Dana changes her phone, her name and her email over one morning two days ago. Ada reads that history one event a
    page: each page holds the next change and a token for the one after, and the last page holds no token."""

    def steps(self, today: date):
        dana = unique("dana")
        yield UserChangeHeard(profile_changed(dana, "dana", moment(today, -2, 9), "phone", "+15550100002", "+15550100012"))
        yield UserChangeHeard(profile_changed(dana, "dana", moment(today, -2, 10), "name", "Dana Customer", "Dana C."))
        yield UserChangeHeard(profile_changed(dana, "dana", moment(today, -2, 11), "email", "dana@example.com",
                                              "dana.c@example.com"))
        history = of_object("user", dana, page_size=1)
        yield ListAuditEvents(history, by=ADMIN)
        yield ListAuditEvents(page_after(history, 1, 1), by=ADMIN)
        yield ListAuditEvents(page_after(history, 2, 1), by=ADMIN)
