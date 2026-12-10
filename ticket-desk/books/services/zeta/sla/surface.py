"""The SLA service as a surface. Every call goes out through `grpcurl`, which reads the service by reflection, signed
in as a standing account at the identity provider's token page.

What the service hears, the surface makes happen as a person doing QA by hand would. A ticket opens, moves and
closes through the ticket service's own calls, made with `grpcurl` as the account the story names. A breach the
clock announced is placed on the `ticket-desk` bus with the bus's own PutEvents call. A timer past its warning or its
due time is written into the service's `sla_timers` table, the one state no call of the product reaches. After each,
the run reads the clock of every ticket the cell opened, as Alex, until it shows what the model says."""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import urllib.error
import urllib.request
from datetime import datetime, timedelta, timezone
from typing import Any

from ostler.book import Arrange, Bearer, BookError, CannotArrange, Done, Environment, GrpcClient, GrpcSurface, Signed

from . import outside
from .endpoints import DeletePolicy, GetTicketSla, ListPolicies, UpsertPolicy
from .fixtures.policies import ADDED, as_seeded, named
from .fixtures.tickets import Ticket
from .model.cast import ADMIN, ALEX, CAST
from .model.records import SEEDED_POLICIES, Team, TicketSlaRecord, policy_key

TICKETS = "ticket.v1.TicketService/"
BUS = "ticket-desk"
REGION = "us-east-1"
TIMERS_TABLE = "sla_timers"
FINAL_ALREADY = "FailedPrecondition"


def _grpcurl() -> str:
    found = shutil.which("grpcurl") or os.path.expanduser("~/go/bin/grpcurl")
    if not os.path.exists(found):
        raise BookError("grpcurl is not on PATH nor in ~/go/bin")
    return found


def _token(provider: str, login: str) -> str:
    try:
        with urllib.request.urlopen(f"{provider}/tokens/{login}", timeout=10) as answer:
            return answer.read().decode().strip()
    except OSError as failed:
        raise BookError(f"{provider} gave no token for {login}: {failed}") from failed


def _enum(kind: str, value: str) -> str:
    return f"TICKET_{kind}_{value.upper()}"


def _instant(moment: datetime) -> str:
    return moment.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


class TicketDeskCallFailed(Exception):
    def __init__(self, code: str, message: str):
        super().__init__(f"{code}: {message}")
        self.code = code


class SlaApi(GrpcSurface):
    name = "sla"

    def __init__(self, environment: Environment):
        sla = environment.address("sla")
        self.binary = _grpcurl()
        super().__init__(GrpcClient(sla, hosts={"sla": sla}, binary=self.binary))
        self.tickets_at = environment.address("ticket")
        self.aws = environment.address("aws").rstrip("/")
        provider = environment.address("oidc")
        self.signed: dict[str, Signed] = {}
        for actor in CAST:
            signed = Signed(lambda login=actor.handle: _token(provider, login))
            self.signed[actor.handle] = signed
            self.client.hold(actor, Bearer(), signed)
        self.standing: tuple[Any, ...] = ()
        self.opened: list[str] = []

    def follow(self, watch: tuple[Any, ...]) -> None:
        super().follow(watch)
        self.standing = tuple(self.watch)

    def restore(self) -> None:
        """Ends every ticket the last cell opened, by cancelling it as Alex through the ticket service, so that no
        timer of the play breaches hours later and pages a team; a ticket already resolved or cancelled is left as it
        is. Then puts the seeded policies back as the seed wrote them and removes a policy only a play adds, both
        through the service's own calls as the admin, and leaves every other policy as it found it."""
        self.end_opened()
        self.watch = self.standing
        listed = {policy_key(p["category"], p["priority"]): p
                  for p in ListPolicies(by=ADMIN).send(self.client).body.get("policies", [])}
        for seeded in SEEDED_POLICIES:
            now = listed.get(seeded.key)
            wanted = {"category": seeded.category, "priority": seeded.priority,
                      "first_response_minutes": seeded.first_response_minutes,
                      "resolution_minutes": seeded.resolution_minutes,
                      "notify_team_lead": seeded.notify_team_lead, "raise_priority": seeded.raise_priority}
            if now is None or any(now.get(k) != v for k, v in wanted.items()):
                UpsertPolicy(as_seeded(seeded.category, seeded.priority), by=ADMIN).send(self.client)
        for category, priority in ADDED:
            if policy_key(category, priority) in listed:
                DeletePolicy(named(category, priority), by=ADMIN).send(self.client)

    def stop(self) -> None:
        try:
            self.end_opened()
        finally:
            super().stop()

    def end_opened(self) -> None:
        for real in self.opened:
            try:
                self.ticket_call(ALEX.handle, "CancelTicket", {"ticket_id": real, "reason": "Closed by the SLA book's play"})
            except TicketDeskCallFailed as refused:
                if refused.code != FINAL_ALREADY:
                    raise BookError(f"the ticket service did not cancel {real}: {refused}") from refused
        self.opened = []

    def perform(self, step: Any) -> Any:
        if isinstance(step, Arrange):
            try:
                self.happen(step)
            except TicketDeskCallFailed as refused:
                raise BookError(f"the ticket service refused {step}: {refused}") from refused
            return Done((), ())
        return super().perform(step)

    def express(self, request: Any, outcome: Any) -> tuple[object, ...]:
        """An outside happening has no answer of its own: what it did shows in the watch. A step the clock causes
        is not sent at all, so it has not even an empty one."""
        if isinstance(request, Arrange):
            return None if getattr(request.carries, "clock", "") else ()
        return super().express(request, outcome)

    def happen(self, step: Arrange[Any]) -> None:
        ticket = step.input()
        if not isinstance(ticket, Ticket) or not ticket.ticket_id:
            raise CannotArrange(f"{step} names no ticket the model opened")
        if isinstance(step, outside.Opens):
            self.open(ticket)
            return
        real = self.client.ids.real(TicketSlaRecord, ticket.ticket_id)
        if real is None:
            raise CannotArrange(f"{step} names {ticket.ticket_id}, which the play never opened")
        if isinstance(step, outside.HandsToTeam):
            self.ticket_call(ALEX.handle, "AssignTicket", {
                "ticket_id": real, "assignee_id": ticket.assignee_id or ALEX.handle,
                "team_id": self.client.ids.minted(Team, ticket.team_id or "")})
        elif isinstance(step, outside.Answers):
            self.ticket_call(ALEX.handle, "AddComment", {"ticket_id": real, "body": "We are looking into it."})
        elif isinstance(step, outside.Moves):
            self.ticket_call(ALEX.handle, "TransitionTicket", {"ticket_id": real,
                                                               "to_status": _enum("STATUS", ticket.to_status or "")})
        elif isinstance(step, outside.Replies):
            self.ticket_call(ticket.customer or "casey", "AddComment", {"ticket_id": real, "body": "Here is what you asked for."})
        elif isinstance(step, outside.Reopens):
            self.ticket_call(ticket.customer or "casey", "ReopenTicket", {"ticket_id": real})
        elif isinstance(step, outside.Reprioritises):
            self.ticket_call(ALEX.handle, "UpdateTicket", {"ticket_id": real,
                                                           "priority": _enum("PRIORITY", ticket.priority or ""),
                                                           "update_mask": {"paths": ["priority"]}})
        elif isinstance(step, outside.Cancels):
            self.ticket_call(ALEX.handle, "CancelTicket", {"ticket_id": real, "reason": "No longer needed"})
        elif isinstance(step, outside.Escalates):
            self.place_breach(real, ticket)
        elif isinstance(step, outside.WarningTimeArrives):
            self.backdate(real, ticket.timer or "response", "warn_at")
        elif isinstance(step, outside.DueTimeArrives):
            self.backdate(real, ticket.timer or "response", "due")
        else:
            raise CannotArrange(f"the surface cannot make {type(step).__name__} happen")

    def open(self, ticket: Ticket) -> None:
        """Opens the ticket as the account the story names and learns the id the ticket service gave it. A new
        ticket is in no team, which the SLA service answers as an empty team id: the client learns that the empty
        id stands for no team, so the read compares it as written."""
        opener = ticket.opened_by or ticket.customer or "casey"
        body = {"title": ticket.title or "A ticket", "description": "Opened by the SLA book's play.",
                "category": _enum("CATEGORY", ticket.category or ""), "priority": _enum("PRIORITY", ticket.priority or "")}
        if ticket.customer and ticket.customer != opener:
            body["on_behalf_of"] = ticket.customer
        made = self.ticket_call(opener, "CreateTicket", body)
        real = made.get("id") or ""
        if not real:
            raise BookError(f"the ticket service opened no ticket for {ticket}: {made}")
        self.client.ids.learn(TicketSlaRecord, ticket.ticket_id, real)
        self.client.ids.learn(Team, "", "")
        self.opened.append(real)
        self.watch = tuple(self.watch) + (GetTicketSla(Ticket(ticket_id=ticket.ticket_id), by=ALEX),)

    def ticket_call(self, login: str, method: str, body: dict[str, Any]) -> dict[str, Any]:
        """One call of the ticket service as the account `login`. A refusal raises with the code grpcurl names."""
        done = subprocess.run([self.binary, "-plaintext", "-H", f"authorization: Bearer {self.signed[login].token}",
                               "-d", json.dumps(body), self.tickets_at, TICKETS + method],
                              capture_output=True, text=True, timeout=30)
        if done.returncode == 0:
            return json.loads(done.stdout or "{}")
        lines = {k.strip(): v.strip() for k, _, v in (line.partition(":") for line in done.stderr.splitlines()) if v}
        raise TicketDeskCallFailed(lines.get("Code", "Unknown"), lines.get("Message", done.stderr.strip()))

    def aws_call(self, service: str, target: str, version: str, body: dict[str, Any]) -> dict[str, Any]:
        day = datetime.now(timezone.utc).strftime("%Y%m%d")
        request = urllib.request.Request(
            self.aws + "/", data=json.dumps(body).encode(), method="POST",
            headers={"Content-Type": f"application/x-amz-json-{version}", "X-Amz-Target": target,
                     "Authorization": f"AWS4-HMAC-SHA256 Credential=test/{day}/{REGION}/{service}/aws4_request, "
                                      "SignedHeaders=host, Signature=ostler"})
        try:
            with urllib.request.urlopen(request, timeout=10) as answer:
                return json.loads(answer.read() or b"{}")
        except urllib.error.HTTPError as failed:
            raise CannotArrange(f"{target} failed: {failed.code} {failed.read().decode(errors='replace')}") from failed

    def place_breach(self, real: str, ticket: Ticket) -> None:
        """Puts `sla.breached` for the ticket's response timer on the bus, as the clock publishes it."""
        detail = {"ticket_id": real, "timer": ticket.timer or "response", "due": _instant(datetime.now(timezone.utc)),
                  "team": self.client.ids.minted(Team, ticket.team_id) if ticket.team_id else ""}
        entry = {"EventBusName": BUS, "Source": "zeta.sla", "DetailType": "sla.breached", "Detail": json.dumps(detail)}
        answer = self.aws_call("events", "AWSEvents.PutEvents", "1.1", {"Entries": [entry]})
        if answer.get("FailedEntryCount"):
            raise CannotArrange(f"the bus refused sla.breached: {answer}")

    def backdate(self, real: str, kind: str, moment: str) -> None:
        """Writes an instant an hour ago into the timer's warning or due time, so the clock's next scan finds it."""
        past = _instant(datetime.now(timezone.utc) - timedelta(hours=1))
        self.aws_call("dynamodb", "DynamoDB_20120810.UpdateItem", "1.0", {
            "TableName": TIMERS_TABLE,
            "Key": {"pk": {"S": "TICKET#" + real}, "sk": {"S": "TIMER#" + kind}},
            "UpdateExpression": "SET #moment = :past",
            "ConditionExpression": "attribute_exists(pk)",
            "ExpressionAttributeNames": {"#moment": moment},
            "ExpressionAttributeValues": {":past": {"S": past}},
        })
