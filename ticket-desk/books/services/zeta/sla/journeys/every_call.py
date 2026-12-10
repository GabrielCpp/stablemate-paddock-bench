"""Every call of the SLA service as one caller, for the journeys that try them all."""

from ..endpoints import DeletePolicy, GetAttainment, GetPolicy, GetTicketSla, ListAtRisk, ListPolicies, UpsertPolicy
from ..fixtures import WEEK, kept_by, named, terms, within


def every_call(ticket, by):
    """Every call of the service, aimed at the ticket and at the policies, as one caller."""
    yield ListPolicies(by=by)
    yield GetPolicy(named("hardware", "normal"), by=by)
    yield UpsertPolicy(terms("hardware", "normal", 1, 1), by=by)
    yield DeletePolicy(named("hardware", "normal"), by=by)
    yield GetTicketSla(ticket, by=by)
    yield ListAtRisk(within(WEEK), by=by)
    yield GetAttainment(kept_by("outsiders"), by=by)

