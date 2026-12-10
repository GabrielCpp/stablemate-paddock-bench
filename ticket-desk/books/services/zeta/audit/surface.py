"""The audit service as a surface. Every call goes out through `grpcurl`, signed in as a standing account of the
sign-in mock. An event another service would announce is placed on the `ticket-desk` bus by this surface, as a person
doing QA by hand would with the bus's own PutEvents call, and the run then reads the entry back until the ingest has
written it."""

from __future__ import annotations

import json
import os
import shutil
from datetime import datetime, timezone
from typing import Any

from ostler.book import Arrange, Bearer, BookError, CannotArrange, Client, Done, Environment, GrpcClient, GrpcSurface, Signed

from .endpoints.audit import GetAuditEvent
from .fixtures.heard import Announced
from .fixtures.names import new_world
from .fixtures.queries import EventKey
from .model.actions import subject
from .model.cast import ADMIN, CAST
from .model.records import AuditEventRecord

BUS = "ticket-desk"
REGION = "us-east-1"


def grpcurl() -> str:
    return shutil.which("grpcurl") or os.path.expanduser("~/go/bin/grpcurl")


class AuditSurface(GrpcSurface):
    name = "audit"

    def __init__(self, environment: Environment):
        audit = environment.address("audit")
        super().__init__(GrpcClient(audit, hosts={"audit": audit}, binary=grpcurl()))
        self.oidc = Client(environment.address("oidc"))
        self.bus = Client(environment.address("bus"))
        self.standing: tuple[Any, ...] = ()
        for actor in CAST:
            self.client.hold(actor, Bearer(), Signed(lambda login=actor.handle: self.token_for(login)))

    def token_for(self, login: str) -> str:
        """The sign-in mock hands out a signed access token for a seeded account by its login."""
        status, raw = self.oidc.transport("GET", f"{self.oidc.base}/tokens/{login}", {}, None)
        if status != 200:
            raise BookError(f"the sign-in mock gave no token for {login}: {status} {raw.decode(errors='replace')}")
        return raw.decode().strip()

    def follow(self, watch: tuple[Any, ...]) -> None:
        super().follow(watch)
        self.standing = tuple(self.watch)

    def restore(self) -> None:
        """Nothing the run made is undone and nothing of anyone else's is touched: the log only grows, and every cell
        names objects of its own. The watch goes back to the standing reads, and the names
        the next steps write get a new tail."""
        self.watch = self.standing
        new_world()

    def perform(self, step: Any) -> Any:
        if isinstance(step, Arrange):
            return self.place(step)
        return super().perform(step)

    def express(self, request: Any, outcome: Any) -> tuple[object, ...]:
        """An event placed on the bus has no answer of its own: what it did shows in the watch."""
        if isinstance(request, Arrange):
            return ()
        return super().express(request, outcome)

    def place(self, step: Arrange[Any]) -> Done:
        """Puts the event on the bus, learns the id the bus gave it, which the ingest writes as the entry's id, and
        watches that entry until it is listed."""
        heard = step.input()
        if not isinstance(heard, Announced) or not heard.id:
            raise CannotArrange(f"{step} names no entry the model wrote")
        source, detail_type, detail = heard.envelope()
        entry = {"EventBusName": BUS, "Source": source, "DetailType": detail_type, "Detail": json.dumps(detail)}
        day = datetime.now(timezone.utc).strftime("%Y%m%d")
        headers = {"Content-Type": "application/x-amz-json-1.1", "X-Amz-Target": "AWSEvents.PutEvents",
                   "Authorization": f"AWS4-HMAC-SHA256 Credential=test/{day}/{REGION}/events/aws4_request, "
                                    "SignedHeaders=host, Signature=ostler"}
        status, raw = self.bus.transport("POST", self.bus.base + "/", headers, json.dumps({"Entries": [entry]}).encode())
        answer = json.loads(raw or b"{}")
        if status != 200 or answer.get("FailedEntryCount"):
            raise CannotArrange(f"the bus refused {detail_type}: {status} {raw.decode(errors='replace')}")
        self.client.ids.learn(AuditEventRecord, heard.id, answer["Entries"][0]["EventId"])
        kind, ident = subject(heard)
        self.watch = self.standing + (GetAuditEvent(EventKey(object_kind=kind, object_id=ident, event_id=heard.id),
                                                    by=ADMIN),)
        return Done((), ())
