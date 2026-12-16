"""The sign-in service as a play uses it: the token an account signs in for, and a new account made through its
management API for each cast member of a journey that sets a flag."""

from __future__ import annotations

import json
import os
import ssl
import urllib.error
import urllib.parse
import urllib.request
import uuid
from dataclasses import dataclass

from ostler.book import Actor, Bearer, BookError, Client, Environment
from ostler.book.gating import renamed

from .cast import ALICE_PASSWORD

ADMIN = ("event-viewer-admin", "event-viewer-admin-secret-not-for-production")
LOGIN = ("event-viewer-login", "event-viewer-login-secret-not-for-production")
API_AUDIENCE = "event-viewer-api"


@dataclass(frozen=True)
class Place:
    """Where the plays reach the sign-in service, the host name it answers to, the management and login clients, and
    Alice's password."""

    address: str
    host: str
    admin: tuple[str, str]
    login: tuple[str, str]
    alice: str


def place_of(environment: Environment) -> Place:
    """The local stack's sign-in service, or the vendor's at the environment's sign-in host, with the clients and
    Alice's password exported in the SIGN_IN_ variables."""
    if "sign-in" not in environment.hosts:
        host = f"{environment.service_name('zeroauthy')}.localhost:18443"
        return Place(environment.address("zeroauthy").rstrip("/"), host, ADMIN, LOGIN, ALICE_PASSWORD)
    address = environment.address("sign-in").rstrip("/")

    def exported(name: str) -> str:
        if not os.environ.get(name):
            raise BookError(f"the sign-in vendor at {address} needs {name} exported, copied from its console")
        return os.environ[name]

    return Place(address, urllib.parse.urlsplit(address).netloc,
                  (exported("SIGN_IN_ADMIN_CLIENT_ID"), exported("SIGN_IN_ADMIN_CLIENT_SECRET")),
                  (exported("SIGN_IN_LOGIN_CLIENT_ID"), exported("SIGN_IN_LOGIN_CLIENT_SECRET")), exported("ALICE_PASSWORD"))


class SignIn:
    def __init__(self, environment: Environment):
        self.place = place_of(environment)

    def new_account(self, handle: str) -> tuple[str, str]:
        """A new user on the sign-in service, as its email and password."""
        email = f"{handle}+{uuid.uuid4().hex[:8]}@example.test"
        password = f"Pw-{uuid.uuid4().hex}-1"
        admin = self.place.admin
        manager = self.token({"grant_type": "client_credentials", "client_id": admin[0], "client_secret": admin[1],
                              "audience": f"https://{self.place.host}/api/v2/"})
        self.ask("POST", "/api/v2/users", {"connection": "Username-Password-Authentication", "email": email,
                                           "password": password, "email_verified": True}, {"Authorization": f"Bearer {manager}"}, json_body=True)
        return email, password

    def fresh_account(self, actor: Actor, client: Client, passwords: dict[str, str]) -> Actor:
        """`actor` as a new account, whose credential `client` holds and whose password `passwords` keeps."""
        email, password = self.new_account(actor.handle)
        fresh = renamed(actor, email)
        client.hold(fresh, Bearer(), self.signed_in(email, password))
        passwords[email] = password
        return fresh

    def signed_in(self, email: str, password: str) -> str:
        login = self.place.login
        return self.token({"grant_type": "password", "client_id": login[0], "client_secret": login[1], "username": email,
                           "password": password, "audience": API_AUDIENCE, "scope": "openid profile email"})

    def token(self, form: dict[str, str]) -> str:
        return str(self.ask("POST", "/oauth/token", form, {})["access_token"])

    def ask(self, method: str, path: str, body: dict[str, object], headers: dict[str, str], json_body: bool = False) -> dict[str, object]:
        data = json.dumps(body).encode() if json_body else urllib.parse.urlencode(body).encode()
        kind = "application/json" if json_body else "application/x-www-form-urlencoded"
        request = urllib.request.Request(self.place.address + path, data=data, method=method,
                                         headers={"Host": self.place.host, "Content-Type": kind, **headers})
        unverified = ssl.create_default_context()
        unverified.check_hostname = False
        unverified.verify_mode = ssl.CERT_NONE
        try:
            with urllib.request.urlopen(request, timeout=10, context=unverified) as reply:
                return json.loads(reply.read() or b"{}")
        except urllib.error.HTTPError as refused:
            raise BookError(f"the sign-in service answered {refused.code} to {method} {path}: "
                            f"{refused.read().decode(errors='replace')}") from None
