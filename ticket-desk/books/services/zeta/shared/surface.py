"""How every account gets its credential before a cell. A person signs in at the oidc mock, which hands a signed JWT
for a login at `GET /tokens/<login>`; the token lives fifteen minutes and `Signed` asks again before it runs out. A
service presents the shared service token, which never runs out."""

from __future__ import annotations

import urllib.request
from datetime import date

from ostler.book import Bearer, BookError, Environment, GrpcClient, GrpcSurface, Signed

from .accounts import CAST, Account
from .places import GRPCURL, OIDC_MOCK_URL, SERVICE_TOKEN


def sign_in(account: Account) -> str:
    """The JWT the oidc mock signs for the account's login."""
    try:
        with urllib.request.urlopen(f"{OIDC_MOCK_URL}/tokens/{account.login}", timeout=10) as reply:
            token = reply.read().decode().strip()
    except OSError as error:
        raise BookError(f"the oidc mock at {OIDC_MOCK_URL} gave no token for {account.login}: {error}") from error
    if not token:
        raise BookError(f"the oidc mock gave an empty token for {account.login}")
    return token


class ZetaSurface(GrpcSurface):
    """One zeta service reached over gRPC, with every standing account holding its credential."""

    host = ""
    client_type: type[GrpcClient] = GrpcClient

    def __init__(self, environment: Environment):
        super().__init__(self.client_type(environment.address(self.host), binary=GRPCURL,
                                          hosts={name: environment.address(name) for name in environment.hosts}))
        for account in CAST:
            if account.login:
                self.client.hold(account, Bearer(), Signed(lambda account=account: sign_in(account)))
            else:
                self.client.hold(account, Bearer(), SERVICE_TOKEN)

    def today(self) -> date:
        return date.today()
