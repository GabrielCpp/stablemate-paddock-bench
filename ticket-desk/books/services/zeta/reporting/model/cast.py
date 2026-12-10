"""Who calls: the standing accounts the user service seeds, each signed in through the identity provider. A handle is
both the login the provider knows and the sub the services see. The reporting service reads only the role."""

from __future__ import annotations

from dataclasses import dataclass

from ostler.book import Actor

CUSTOMER = "customer"
AGENT = "agent"
ADMIN_ROLE = "admin"
STAFF = (AGENT, ADMIN_ROLE)


@dataclass(frozen=True)
class Person(Actor):
    role: str = CUSTOMER


ADMIN = Person("admin", role=ADMIN_ROLE)
ALEX = Person("alex", role=AGENT)
CASEY = Person("casey", role=CUSTOMER)

CAST = (ADMIN, ALEX, CASEY)


def role_of(by: Actor | None) -> str:
    return getattr(by, "role", "")
