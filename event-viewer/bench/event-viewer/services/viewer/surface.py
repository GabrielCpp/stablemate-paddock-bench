"""The viewer as a play reaches it: the API over HTTP as the accounts the sign-in service holds, and the program typed at
a prompt with no setting."""

from __future__ import annotations

from ostler.book import Actor, Bearer, Client, CommandsBeside, Environment, error_field

from ..shared.cast import ALICE
from ..shared.program import program
from ..shared.sign_in import SignIn


def plain_or_error(body: object) -> str:
    return body.decode().strip() if isinstance(body, bytes) else error_field(body)


class Viewer(CommandsBeside):
    host = "viewer"

    def __init__(self, environment: Environment):
        self.sign_in = SignIn(environment)
        self.passwords = {ALICE.identity: self.sign_in.place.alice}
        address = environment.address("viewer")
        super().__init__(Client(address, hosts={"viewer": address}, message_of=plain_or_error), program("viewer", {}))
        self.client.hold(ALICE, Bearer(), self.sign_in.signed_in(ALICE.identity, self.passwords[ALICE.identity]))

    def restore(self) -> None:
        return None

    def account(self, actor: Actor) -> dict[str, str]:
        """What `actor` types on the sign-in form."""
        return {"username": actor.identity, "password": self.passwords[actor.identity]}

    def fresh_account(self, actor: Actor) -> Actor:
        return self.sign_in.fresh_account(actor, self.client, self.passwords)
