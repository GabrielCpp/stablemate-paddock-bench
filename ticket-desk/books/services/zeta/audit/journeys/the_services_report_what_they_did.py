from datetime import date

from ostler.book import Journey

from ..endpoints.audit import ListAuditEvents
from ..fixtures import asset_changed, moment, notified, of_object, profile_changed, report_ready, sla_breach, unique
from ..model.cast import ADMIN
from ..outside import AssetChangeHeard, NotificationSentHeard, ReportReadyHeard, SlaBreachHeard, UserChangeHeard


class TheServicesReportWhatTheyDid(Journey):
    """The services leave their own trail. The weekly report is ready; a desk phone's location changed yesterday and
    Alex was told on two channels; a digest went out about nothing in particular; a ticket's first response timer
    breached; and an import changed a user without saying who did it. Ada finds each under the object it is about:
    the report, the phone with its change first, the notification itself, the ticket, and the user, by `unknown`."""

    def steps(self, today: date):
        report = unique("report")
        phone = unique("deskphone")
        digest = unique("notification")
        ticket = unique("breached-ticket")
        user = unique("imported-user")
        yield ReportReadyHeard(report_ready(report, "weekly"))
        yield AssetChangeHeard(asset_changed(phone, "admin", moment(today, -1, 8), "location", "Floor 2", "Floor 3"))
        yield NotificationSentHeard(notified("notification-2", "alex", "asset_updated", ("email", "push"), asset=phone))
        yield NotificationSentHeard(notified(digest, "casey", "digest", ("email",)))
        yield SlaBreachHeard(sla_breach(ticket, moment(today, -1, 9)))
        yield UserChangeHeard(profile_changed(user, "", moment(today, -1, 7), "email", "old@example.com", "new@example.com"))
        yield ListAuditEvents(of_object("report", report), by=ADMIN)
        yield ListAuditEvents(of_object("asset", phone), by=ADMIN)
        yield ListAuditEvents(of_object("notification", digest), by=ADMIN)
        yield ListAuditEvents(of_object("ticket", ticket), by=ADMIN)
        yield ListAuditEvents(of_object("user", user), by=ADMIN)
