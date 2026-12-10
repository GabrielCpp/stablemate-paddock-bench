"""The notifications service as a surface. Every call goes out through `grpcurl` with the caller's bearer token: a
person's comes from the identity provider's token route, the system's is the stack's service token.

An outside event is performed here. A service's request is the SendNotification call, sent with the service token. Every
other event is published on the `ticket-desk` bus with PutEvents, under the source and detail type its publisher uses.
Either way the bus answers with the event's id, and each notification's id is the first 32 hex digits of the sha256 of
`<event id>|<recipient>`, so the surface learns the id of every notification the model expects before the watch reads.

`restore()` puts the world back through the service's own calls before each cell, and `stop()` does the same at the
end. It unregisters every phone the run registered and every token the book names in `PHONES`, because a phone keeps
adding push to its owner's notifications. It registers again Casey's phone from the stack's seed, the one shared record
the run may have removed. It removes no notification: no call can, and every list is read for the ids the run made."""

from __future__ import annotations

import hashlib
import json
import re
import shutil
import urllib.request
from pathlib import Path
from typing import Any

from ostler.book import Arrange, Bearer, BookError, Done, Environment, GrpcClient, GrpcSurface, Signed, checkout

from .endpoints import RegisterDevice, SendNotification, UnregisterDevice
from .fixtures.devices import PHONES, forgotten, phone
from .model.cast import CASEY, PEOPLE, SEEDED_TOKEN, SERVICE, STRANGER
from .model.records import NotificationRecord
from .outside import AServiceAsks

BUS_NAME = "ticket-desk"
BEARER = Bearer()


def grpcurl() -> str:
    found = shutil.which("grpcurl")
    if found:
        return found
    fallback = Path.home() / "go" / "bin" / "grpcurl"
    if fallback.exists():
        return str(fallback)
    raise BookError("grpcurl is on no PATH and not in ~/go/bin: install it with `go install "
                    "github.com/fullstorydev/grpcurl/cmd/grpcurl@latest`")


def zeta_root() -> Path:
    try:
        return Path(checkout("zeta"))
    except Exception:
        return Path(__file__).resolve().parents[3] / "zeta"


def service_token() -> str:
    """The service token the stack's compose file gives every backend, read where the stack keeps it."""
    compose = (zeta_root() / "docker-compose.yml").read_text()
    found = re.search(r"^\s*SERVICE_TOKEN:\s*(\S+)\s*$", compose, re.MULTILINE)
    if found is None:
        raise BookError("the zeta compose file names no SERVICE_TOKEN")
    return found.group(1)


def notification_id(event_id: str, recipient: str) -> str:
    return hashlib.sha256(f"{event_id}|{recipient}".encode()).hexdigest()[:32]


class NotificationsSurface(GrpcSurface):
    name = "notifications"

    def __init__(self, environment: Environment):
        address = environment.address("notifications")
        super().__init__(GrpcClient(address, hosts={"notifications": address}, binary=grpcurl()))
        self.environment = environment
        self.oidc = environment.address("oidc").rstrip("/")
        self.bus = environment.address("bus").rstrip("/")
        self.phones: set[tuple[str, str]] = set()
        for person in PEOPLE.values():
            self.client.hold(person, BEARER, Signed(lambda handle=person.handle: self.signed_token(handle)))
        self.client.hold(SERVICE, BEARER, service_token())
        self.client.hold(STRANGER, BEARER, "a-token-no-identity-provider-signed")

    def signed_token(self, handle: str) -> str:
        with urllib.request.urlopen(f"{self.oidc}/tokens/{handle}", timeout=10) as answer:
            return answer.read().decode().strip()

    def restore(self) -> None:
        owners = {(handle, token) for handle, token in PHONES.items()} | self.phones
        for handle, token in sorted(owners):
            UnregisterDevice(forgotten(token), by=PEOPLE[handle]).send(self.client)
        RegisterDevice(phone(SEEDED_TOKEN, "android", "1.0.0"), by=CASEY).send(self.client)
        self.phones.clear()

    def stop(self) -> None:
        self.restore()
        super().stop()

    def send(self, call: Any) -> Any:
        reply = super().send(call)
        if isinstance(call, RegisterDevice) and not reply.refusal:
            by = getattr(call, "by", None)
            body = reply.body if isinstance(reply.body, dict) else {}
            token = body.get("push_token") or ""
            if by is not None and getattr(by, "handle", "") in PEOPLE and token:
                self.phones.add((by.handle, token))
        return reply

    def perform(self, step: Any) -> Any:
        if isinstance(step, Arrange):
            self.happen(step)
            return Done((), ())
        return super().perform(step)

    def express(self, request: Any, outcome: Any) -> tuple[object, ...]:
        if isinstance(request, Arrange):
            return ()
        return super().express(request, outcome)

    def happen(self, step: Arrange[Any]) -> None:
        fixture = step.input()
        if isinstance(step, AServiceAsks):
            reply = SendNotification(fixture, by=SERVICE).send(self.client)
            if reply.refusal:
                raise BookError(f"the service's request was refused: {reply.refusal}")
            event_id = str(reply.body["event_id"])
        else:
            assert step.heard is not None
            event_id = self.publish(step.heard.source, step.heard.name, fixture.wire())
        for recipient, model_id in (getattr(fixture, "notified", None) or {}).items():
            self.client.ids.learn(NotificationRecord, model_id, notification_id(event_id, recipient))

    def publish(self, source: str, detail_type: str, detail: dict[str, Any]) -> str:
        entry = {"EventBusName": BUS_NAME, "Source": source, "DetailType": detail_type, "Detail": json.dumps(detail)}
        request = urllib.request.Request(
            self.bus + "/", data=json.dumps({"Entries": [entry]}).encode(), method="POST",
            headers={"X-Amz-Target": "AWSEvents.PutEvents", "Content-Type": "application/x-amz-json-1.1",
                     "Authorization": "AWS4-HMAC-SHA256 Credential=test/20260101/us-east-1/events/aws4_request, "
                                      "SignedHeaders=host, Signature=book"})
        with urllib.request.urlopen(request, timeout=10) as answer:
            out = json.loads(answer.read())
        if out.get("FailedEntryCount"):
            raise BookError(f"the bus refused {detail_type}: {out}")
        return str(out["Entries"][0]["EventId"])
