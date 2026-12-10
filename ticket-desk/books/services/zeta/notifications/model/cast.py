"""The accounts a step can name. Every one is a standing account of the stack's seed: the identity provider signs in
only these six, and the user service knows only them, so no cell can make a fresh one. The service token signs in as
the system, which is how other services reach this one."""

from __future__ import annotations

from dataclasses import dataclass

from ostler.book import Actor


@dataclass(frozen=True)
class Account(Actor):
    role: str = "customer"
    phone: str = ""
    team: str = ""

    @property
    def staff(self) -> bool:
        return self.role in ("agent", "admin", "system")


CASEY = Account("casey", role="customer", phone="+15550100001")
DANA = Account("dana", role="customer", phone="+15550100002")
ALEX = Account("alex", role="agent", phone="+15550100003", team="workplace")
BLAIR = Account("blair", role="agent", phone="+15550100004", team="network")
MORGAN = Account("morgan", role="agent", phone="+15550100005", team="workplace")
ADMIN = Account("admin", role="admin", phone="+15550100006")
SERVICE = Account("svc", role="system")
STRANGER = Account("stranger", role="customer")

PEOPLE = {a.handle: a for a in (CASEY, DANA, ALEX, BLAIR, MORGAN, ADMIN)}
READERS = (CASEY, DANA, ALEX, BLAIR, MORGAN)
LEADS = {"workplace": "morgan", "network": "blair"}

SEEDED_TOKEN = "device-token-casey-1"

CAST = (CASEY, DANA, ALEX, BLAIR, MORGAN, ADMIN, SERVICE, STRANGER)
