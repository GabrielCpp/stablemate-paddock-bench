"""The standing accounts the user service seeds, each signed in through the identity provider.
The asset service reads only the role: an agent or an admin is staff, a customer is not."""

from __future__ import annotations

from dataclasses import dataclass

from ostler.book import Actor

STAFF_ROLES = ("agent", "admin")


@dataclass(frozen=True)
class Account(Actor):
    role: str = "customer"

    @property
    def staff(self) -> bool:
        return self.role in STAFF_ROLES


ALEX = Account("alex", role="agent")
ADMIN = Account("admin", role="admin")
CASEY = Account("casey", role="customer")
DANA = Account("dana", role="customer")

CAST = (ALEX, ADMIN, CASEY, DANA)

PEOPLE = ("casey", "dana", "alex", "blair", "morgan", "admin")
"""Every sub the user service seeds, which an assignment may name."""
