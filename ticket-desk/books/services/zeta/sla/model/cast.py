"""The standing accounts the user service seeds, each signed in at the identity provider's token page. The SLA
service reads only the role: an agent or an admin is staff, and only an admin edits policies."""

from __future__ import annotations

from dataclasses import dataclass

from ostler.book import Actor


@dataclass(frozen=True)
class Account(Actor):
    role: str = "customer"

    @property
    def staff(self) -> bool:
        return self.role in ("agent", "admin")

    @property
    def admin(self) -> bool:
        return self.role == "admin"


ALEX = Account("alex", role="agent")
ADMIN = Account("admin", role="admin")
CASEY = Account("casey", role="customer")
DANA = Account("dana", role="customer")

CAST = (ALEX, ADMIN, CASEY, DANA)
