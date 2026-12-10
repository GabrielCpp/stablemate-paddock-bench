"""The standing accounts every zeta service knows. The identity provider of the stack, the oidc mock, signs a token for
each of them, and the user service keeps the same people with their role and team: both are filled from
`internal/seeddata`. No environment the books run in can make a new account, so every actor here is a standing one and
none is `fresh`."""

from __future__ import annotations

from dataclasses import dataclass

from ostler.book import Actor

CUSTOMER = "customer"
AGENT = "agent"
ADMIN_ROLE = "admin"
SYSTEM_ROLE = "system"


@dataclass(frozen=True)
class Account(Actor):
    """A person or a service as the stack knows it: the sub every record names, the role the token carries, the team
    the user service gives an agent, and the name the user service answers for the sub."""

    role: str = CUSTOMER
    team: str = ""
    name: str = ""
    login: str = ""

    @property
    def sub(self) -> str:
        return self.handle

    @property
    def staff(self) -> bool:
        return self.role in (AGENT, ADMIN_ROLE, SYSTEM_ROLE)

    @property
    def person(self) -> bool:
        """An account the user service keeps, which a ticket may name as a customer, an assignee or a watcher."""
        return self.role != SYSTEM_ROLE


CASEY = Account("casey", role=CUSTOMER, name="Casey Customer", login="casey")
DANA = Account("dana", role=CUSTOMER, name="Dana Customer", login="dana")
ALEX = Account("alex", role=AGENT, team="workplace", name="Alex Agent", login="alex")
BLAIR = Account("blair", role=AGENT, team="network", name="Blair Agent", login="blair")
MORGAN = Account("morgan", role=AGENT, team="workplace", name="Morgan Lead", login="morgan")
ADMIN = Account("admin", role=ADMIN_ROLE, name="Ada Admin", login="admin")
SERVICE = Account("svc", role=SYSTEM_ROLE, name="")

PEOPLE = (CASEY, DANA, ALEX, BLAIR, MORGAN, ADMIN)
CAST = (*PEOPLE, SERVICE)


def person(sub: str) -> Account | None:
    """The standing person who goes by `sub`, or None when the user service knows nobody by it."""
    return next((p for p in PEOPLE if p.sub == sub), None)
