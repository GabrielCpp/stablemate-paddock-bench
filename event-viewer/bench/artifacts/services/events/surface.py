"""The events API as a surface. Each cast member of a journey that sets a flag is a new account on the sign-in service,
made through its management API, and the client holds the token that account signs in for."""

from __future__ import annotations

import json
import os
import ssl
import urllib.error
import urllib.parse
import urllib.request
import uuid
from dataclasses import dataclass
from typing import Any

from ostler.book import Actor, Bearer, BookError, Client, Environment, error_field
from ostler.book.gating import renamed
from ostler.book.httpsurface import HttpSurface
from ostler.book.screen import Interaction, Phase, Screen, Viewport

from .cast import ALICE, ALICE_PASSWORD
from .page import EventsPage
from .screens import SCREENS


def plain_or_error(body: object) -> str:
    return body.decode().strip() if isinstance(body, bytes) else error_field(body)

ADMIN = ("event-viewer-admin", "event-viewer-admin-secret-not-for-production")
LOGIN = ("event-viewer-login", "event-viewer-login-secret-not-for-production")
API_AUDIENCE = "event-viewer-api"


@dataclass(frozen=True)
class SignIn:
    """Where the plays reach the sign-in service, the host name it answers to, the management and login clients, and
    Alice's password."""

    address: str
    host: str
    admin: tuple[str, str]
    login: tuple[str, str]
    alice: str


def sign_in_of(environment: Environment) -> SignIn:
    """The local stack's sign-in service, or the vendor's at the environment's sign-in host, with the clients and
    Alice's password exported in the SIGN_IN_ variables."""
    if "sign-in" not in environment.hosts:
        host = f"{environment.service_name('zeroauthy')}.localhost:18443"
        return SignIn(environment.address("zeroauthy").rstrip("/"), host, ADMIN, LOGIN, ALICE_PASSWORD)
    address = environment.address("sign-in").rstrip("/")

    def exported(name: str) -> str:
        if not os.environ.get(name):
            raise BookError(f"the sign-in vendor at {address} needs {name} exported, copied from its console")
        return os.environ[name]

    return SignIn(address, urllib.parse.urlsplit(address).netloc,
                  (exported("SIGN_IN_ADMIN_CLIENT_ID"), exported("SIGN_IN_ADMIN_CLIENT_SECRET")),
                  (exported("SIGN_IN_LOGIN_CLIENT_ID"), exported("SIGN_IN_LOGIN_CLIENT_SECRET")), exported("ALICE_PASSWORD"))


class EventsApi(HttpSurface):
    host = "api"

    def __init__(self, environment: Environment):
        super().__init__(Client(environment.address("api"), hosts={"api": environment.address("api")}, message_of=plain_or_error))
        self.sign_in = sign_in_of(environment)
        self.client.hold(ALICE, Bearer(), self.signed_in(ALICE.identity, self.sign_in.alice))
        self.passwords = {ALICE.identity: self.sign_in.alice}
        self.page = EventsPage(environment, SCREENS, self.passwords)

    def start(self) -> None:
        self.page.start()

    def stop(self) -> None:
        self.page.stop()

    def restore(self) -> None:
        return None

    def perform(self, request: Any) -> Any:
        return self.page.perform(request) if isinstance(request, Interaction) else super().perform(request)

    def express(self, request: Any, outcome: Any) -> Any:
        return None if isinstance(request, Interaction) else super().express(request, outcome)

    def phase_faults(self, screen: type[Screen], phase: Phase, states: Any) -> list[str]:
        return self.page.phase_faults(screen, phase, states)

    def arrive(self, screen: type[Screen]) -> bool | None:
        return self.page.arrive(screen)

    def on(self, screen: type[Screen]) -> bool | None:
        return self.page.on(screen)

    @property
    def viewport(self) -> Viewport | None:
        return self.page.viewport

    def fit(self, viewport: Viewport | None) -> None:
        self.page.fit(viewport)

    def strays(self) -> list[str]:
        return self.page.strays()

    def fresh_account(self, actor: Actor) -> Actor:
        """A new user on the sign-in service for `actor`, signed in: the client holds its token."""
        email = f"{actor.handle}+{uuid.uuid4().hex[:8]}@example.test"
        password = f"Pw-{uuid.uuid4().hex}-1"
        admin = self.sign_in.admin
        manager = self.token({"grant_type": "client_credentials", "client_id": admin[0], "client_secret": admin[1],
                              "audience": f"https://{self.sign_in.host}/api/v2/"})
        self.ask("POST", "/api/v2/users", {"connection": "Username-Password-Authentication", "email": email,
                                           "password": password, "email_verified": True}, {"Authorization": f"Bearer {manager}"}, json_body=True)
        fresh = renamed(actor, email)
        self.client.hold(fresh, Bearer(), self.signed_in(email, password))
        self.passwords[email] = password
        return fresh

    def signed_in(self, email: str, password: str) -> str:
        login = self.sign_in.login
        return self.token({"grant_type": "password", "client_id": login[0], "client_secret": login[1], "username": email,
                           "password": password, "audience": API_AUDIENCE, "scope": "openid profile email"})

    def token(self, form: dict[str, str]) -> str:
        return str(self.ask("POST", "/oauth/token", form, {})["access_token"])

    def ask(self, method: str, path: str, body: dict[str, object], headers: dict[str, str], json_body: bool = False) -> dict[str, object]:
        data = json.dumps(body).encode() if json_body else urllib.parse.urlencode(body).encode()
        kind = "application/json" if json_body else "application/x-www-form-urlencoded"
        request = urllib.request.Request(self.sign_in.address + path, data=data, method=method,
                                         headers={"Host": self.sign_in.host, "Content-Type": kind, **headers})
        unverified = ssl.create_default_context()
        unverified.check_hostname = False
        unverified.verify_mode = ssl.CERT_NONE
        try:
            with urllib.request.urlopen(request, timeout=10, context=unverified) as reply:
                return json.loads(reply.read() or b"{}")
        except urllib.error.HTTPError as refused:
            raise BookError(f"the sign-in service answered {refused.code} to {method} {path}: "
                            f"{refused.read().decode(errors='replace')}") from None
