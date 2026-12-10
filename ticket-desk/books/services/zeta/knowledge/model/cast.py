"""The standing accounts of the ticket desk that the knowledge book signs in as. The OIDC mock issues each one a token,
and the user service tells the knowledge service the account's role. Agents and admins are staff: they manage
articles. Customers read and rate published ones. Every account is shared with every cell and every other book, so no
actor is fresh: nothing the book does counts an account's whole history."""

from __future__ import annotations

from dataclasses import dataclass

from ostler.book import Actor

STAFF_ROLES = ("agent", "admin", "system")


@dataclass(frozen=True)
class Person(Actor):
    role: str = "customer"

    @property
    def staff(self) -> bool:
        return self.role in STAFF_ROLES


ALEX = Person("alex", role="agent")
MORGAN = Person("morgan", role="agent")
ADMIN = Person("admin", role="admin")
CASEY = Person("casey", role="customer")
DANA = Person("dana", role="customer")

CAST = (ALEX, MORGAN, ADMIN, CASEY, DANA)


def is_staff(by: Actor | None) -> bool:
    return isinstance(by, Person) and by.staff
