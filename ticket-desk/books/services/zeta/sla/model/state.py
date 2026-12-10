"""The SLA service's state: the policies, which start as the seed wrote them, and the clocks of the tickets the play
opened."""

from __future__ import annotations

from datetime import date

from ostler.book import Collection, Create, Index, State, Transaction, Unique

from .records import DEFAULT_FIRST, DEFAULT_SOLVE, SEEDED_POLICIES, PolicyRecord, TicketSlaRecord


class SlaDesk(State):
    policies = Collection(PolicyRecord, Unique("key"))
    tickets = Collection(TicketSlaRecord, Unique("ticket_id"), Index("team_id"))

    def __init__(self, today: date):
        super().__init__(today)
        self.commit(Transaction(*(Create(self.policies, policy) for policy in SEEDED_POLICIES)))

    def rows(self) -> tuple[object, ...]:
        """The service watches no list of its own: the surface reads the clock of each ticket the play opened."""
        return ()

    def policy(self, key: str) -> PolicyRecord | None:
        return self.policies.get(key) if key else None

    def ticket(self, ticket_id: str | None) -> TicketSlaRecord | None:
        return self.tickets.get(ticket_id) if ticket_id else None

    def listed_policies(self) -> list[PolicyRecord]:
        return sorted(self.policies, key=lambda p: p.key)

    def resolve(self, category: str, priority: str) -> PolicyRecord:
        """The policy a ticket is held to: its own category and priority, else the first policy of its priority in
        the order of `category#priority`, else 480 and 2400 minutes."""
        listed = self.listed_policies()
        for p in listed:
            if p.category == category and p.priority == priority:
                return p
        for p in listed:
            if p.priority == priority:
                return p
        return PolicyRecord("#" + priority, "", priority, DEFAULT_FIRST, DEFAULT_SOLVE, True, False)
