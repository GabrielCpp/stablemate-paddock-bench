"""The standing accounts that call the audit service, as the seed and the sign-in mock provision them. The service asks
the user service who the caller is; only an admin, or another service with the service token, reads the log."""

from __future__ import annotations

from dataclasses import dataclass

from ostler.book import Actor


@dataclass(frozen=True)
class Member(Actor):
    role: str = "customer"

    @property
    def admin(self) -> bool:
        return self.role in ("admin", "system")


ADMIN = Member("admin", role="admin")
ALEX = Member("alex", role="agent")
CASEY = Member("casey", role="customer")

CAST = (ADMIN, ALEX, CASEY)
