"""Ask a running ticket-desk stack about each planted defect: `probe.py <addresses.json> <answers.json>`.

It writes, for each defect id, whether the build behaves (`right`) and what was seen. It changes the desk's data,
so give it a stack that was just started.
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid
from collections.abc import Callable
from pathlib import Path
from typing import Any

Answer = dict[str, Any]
Seen = tuple[bool, object]

USERS = ("casey", "dana", "alex", "blair", "admin")
RPC = {
    "ticket": "ticket.v1.TicketService",
    "user": "user.v1.UserService",
    "asset": "asset.v1.AssetService",
    "sla": "sla.v1.SlaService",
    "attachment": "attachment.v1.AttachmentService",
    "audit": "audit.v1.AuditService",
    "reporting": "reporting.v1.ReportingService",
}
PROBES: dict[str, Callable[[Desk], Seen]] = {}


def probe(defect: str) -> Callable[[Callable[[Desk], Seen]], Callable[[Desk], Seen]]:
    def keep(fn: Callable[[Desk], Seen]) -> Callable[[Desk], Seen]:
        PROBES[defect] = fn
        return fn

    return keep


class Desk:
    """The running stack, as each seeded user reaches it."""

    def __init__(self, addresses: dict[str, str]) -> None:
        self.at = {name: f"127.0.0.1:{urllib.parse.urlsplit(url).port}" for name, url in addresses.items()}
        self.tokens = {user: self._token(user) for user in USERS}

    def text(self, service: str, path: str) -> str:
        with urllib.request.urlopen(f"http://{self.at[service]}{path}", timeout=30) as answer:
            return answer.read().decode()

    def _token(self, user: str) -> str:
        raw = self.text("sign-in", f"/tokens/{user}").strip()
        return json.loads(raw)["access_token"] if raw.startswith("{") else raw

    def rpc(self, service: str, method: str, who: str, **body: object) -> Answer:
        done = subprocess.run(
            ["grpcurl", "-plaintext", "-emit-defaults", "-H", f"authorization: Bearer {self.tokens[who]}",
             "-d", json.dumps(body), self.at[service], f"{RPC[service]}/{method}"],
            capture_output=True, text=True, check=False, timeout=60,
        )
        if done.returncode:
            code = re.search(r"Code: (\w+)", done.stderr)
            if code is None:
                raise RuntimeError(f"{service}.{method}: {done.stderr.strip()[:300]}")
            return {"error": code[1]}
        return json.loads(done.stdout or "{}")

    def rest(self, method: str, path: str, who: str, body: object = None) -> Answer:
        asked = urllib.request.Request(
            f"http://{self.at['mobile-gateway']}{path}", method=method,
            data=None if body is None else json.dumps(body).encode(),
            headers={"Authorization": f"Bearer {self.tokens[who]}", "Content-Type": "application/json"},
        )
        try:
            with urllib.request.urlopen(asked, timeout=30) as answer:
                return json.loads(answer.read() or b"{}")
        except urllib.error.HTTPError as refused:
            return {"error": refused.code}

    def settled(self, method: str, who: str, tries: int = 20, **body: object) -> Answer:
        """A ticket write, sent again while another service's write to the same ticket makes it fail."""
        answer: Answer = {}
        for _ in range(tries):
            answer = self.rpc("ticket", method, who, **body)
            if answer.get("error") != "FailedPrecondition":
                break
            time.sleep(0.4)
        return answer

    def ticket(self, ticket_id: str) -> Answer:
        return self.rpc("ticket", "GetTicket", "alex", ticket_id=ticket_id)["ticket"]

    def new_ticket(self, who: str = "casey") -> str:
        """A new ticket whose SLA timers have started."""
        made = self.rpc("ticket", "CreateTicket", who, title=f"probe {uuid.uuid4().hex[:6]}", category="TICKET_CATEGORY_SOFTWARE")
        for _ in range(40):
            if (self.ticket(made["id"]).get("sla") or {}).get("resolutionDue"):
                return made["id"]
            time.sleep(0.5)
        raise RuntimeError(f"{made['id']}: its SLA timers never started")

    def moved_ticket(self, *statuses: str) -> str:
        ticket_id = self.new_ticket()
        for status in statuses:
            answer = self.settled("TransitionTicket", "alex", ticket_id=ticket_id, to_status=f"TICKET_STATUS_{status}")
            if "error" in answer:
                raise RuntimeError(f"{ticket_id} could not move to {status}: {answer['error']}")
            time.sleep(1.5)
        return ticket_id


@probe("T1")
def open_to_resolved(desk: Desk) -> Seen:
    answer = desk.settled("TransitionTicket", "alex", 4, ticket_id=desk.new_ticket(), to_status="TICKET_STATUS_RESOLVED")
    return answer.get("error") == "FailedPrecondition", answer.get("error") or answer.get("status")


@probe("T2")
def customer_reply_resumes(desk: Desk) -> Seen:
    ticket_id = desk.moved_ticket("IN_PROGRESS", "PENDING_CUSTOMER")
    desk.settled("AddComment", "casey", ticket_id=ticket_id, body="here")
    status = desk.ticket(ticket_id)["status"]
    return status == "TICKET_STATUS_IN_PROGRESS", status


@probe("T3")
def staff_reopen(desk: Desk) -> Seen:
    answer = desk.settled("ReopenTicket", "blair", 4, ticket_id=desk.moved_ticket("IN_PROGRESS", "RESOLVED"))
    return answer.get("error") == "PermissionDenied", answer.get("error") or answer.get("status")


@probe("T4")
def comment_on_closed(desk: Desk) -> Seen:
    answer = desk.settled("AddComment", "casey", 4, ticket_id=desk.moved_ticket("IN_PROGRESS", "RESOLVED", "CLOSED"), body="late")
    return answer.get("error") == "FailedPrecondition", answer.get("error") or "accepted"


@probe("T5")
def open_first(desk: Desk) -> Seen:
    desk.moved_ticket("IN_PROGRESS", "RESOLVED", "CLOSED")
    listed = [row["status"] for row in desk.rpc("ticket", "ListMyTickets", "casey", page_size=100)["tickets"]]
    ended = [status in ("TICKET_STATUS_CLOSED", "TICKET_STATUS_CANCELLED") for status in listed]
    return any(ended) and not all(ended) and ended == sorted(ended), listed[:4]


@probe("C1")
def internal_comments(desk: Desk) -> Seen:
    def internal(who: str) -> int:
        return sum(1 for row in desk.rpc("ticket", "ListComments", who, ticket_id="TD-3")["comments"] if row["internal"])

    seen = {"agent": internal("alex"), "customer": internal("casey")}
    return seen["agent"] > 0 and seen["customer"] == 0, seen


@probe("G1")
def unread_count(desk: Desk) -> Seen:
    unread = desk.rest("GET", "/v1/notifications?pageSize=100", "casey")["unreadCount"]
    home = desk.rest("GET", "/v1/home", "casey")["unreadCount"]
    return unread > 1 and home == unread, {"home": home, "unread": unread}


@probe("G2")
def reopen_offered_on_closed(desk: Desk) -> Seen:
    detail = desk.rest("GET", "/v1/tickets/TD-8", "dana")
    seen = {"status": detail["ticket"]["status"], "canReopen": detail["canReopen"]}
    return seen == {"status": "closed", "canReopen": False}, seen


@probe("G3")
def problem_names_its_device(desk: Desk) -> Seen:
    asset = desk.rest("GET", "/v1/assets", "casey")["assets"][0]["id"]
    made = desk.rest("POST", f"/v1/assets/{asset}:reportProblem", "casey", {"description": "broken"})
    linked = desk.ticket(made["id"])["assetIds"]
    return linked == [asset], linked


@probe("G4")
def second_rating(desk: Desk) -> Seen:
    answers = [desk.rest("POST", "/v1/articles/KB-1:rate", "dana", {"helpful": True}) for _ in range(2)]
    return "error" in answers[1], answers[1].get("error") or "counted"


@probe("G5")
def sms_kept_apart_from_push(desk: Desk) -> Seen:
    sent = {"settings": {"channels": [{"kind": "ticket.comment", "push": True, "sms": False}]}}
    kept = next(row for row in desk.rest("PUT", "/v1/preferences", "casey", sent)["channels"] if row["kind"] == "ticket.comment")
    return kept["push"] and not kept["sms"], kept


@probe("K1")
def drafts_suggested(desk: Desk) -> Seen:
    found = desk.rest("GET", "/v1/articles:suggest?title=wifi%20disconnecting&category=network", "casey")["articles"]
    titles = [row["title"] for row in found]
    return not any("Wi-Fi keeps" in title for title in titles), titles


@probe("A1")
def repaired_goes_back_to_holder(desk: Desk) -> Seen:
    desk.rpc("asset", "MarkInRepair", "alex", asset_id="AS-6")
    asset = desk.rpc("asset", "MarkRepaired", "alex", asset_id="AS-6")
    return bool(asset["holderId"]) and asset["status"] == "ASSET_STATUS_ASSIGNED", [asset["status"], asset["holderId"]]


@probe("S1")
def cancel_stops_timer(desk: Desk) -> Seen:
    ticket_id = desk.new_ticket()
    desk.settled("CancelTicket", "alex", ticket_id=ticket_id, reason="duplicate")
    timer: Answer = {}
    for _ in range(20):
        timer = desk.rpc("sla", "GetTicketSla", "alex", ticket_id=ticket_id)["resolution"]
        if timer.get("stopped"):
            break
        time.sleep(0.5)
    return bool(timer.get("stopped")), {name: timer.get(name) for name in ("running", "stopped")}


@probe("N1")
def sms_preference(desk: Desk) -> Seen:
    """casey keeps texts on and dana turns them off, so a text to casey shows when the dispatch has run."""
    word = uuid.uuid4().hex[:8]
    for who, sms in (("casey", True), ("dana", False)):
        desk.rpc("user", "SetPreferences", who, preferences={"kinds": [{"kind": "ticket.comment", "push": False, "sms": sms}]})
    for who in ("dana", "casey"):
        desk.settled("AddComment", "alex", ticket_id=desk.new_ticket(who), body=f"{who}-{word}")
    sent = ""
    for _ in range(60):
        sent = desk.text("messaging", "/messages")
        if f"casey-{word}" in sent:
            break
        time.sleep(0.5)
    time.sleep(3)
    sent = desk.text("messaging", "/messages")
    seen = {who: f"{who}-{word}" in sent for who in ("casey", "dana")}
    return seen == {"casey": True, "dana": False}, seen


@probe("F1")
def watcher_deletes(desk: Desk) -> Seen:
    upload = desk.rpc("attachment", "StartUpload", "casey", owner_kind="ticket", owner_id="TD-1", file_name="x.txt", content_type="text/plain", size=3)
    desk.settled("AddWatcher", "alex", ticket_id="TD-1", user_id="dana")
    answer = desk.rpc("attachment", "DeleteAttachment", "dana", attachment_id=upload["attachment"]["id"])
    return answer.get("error") == "PermissionDenied", answer.get("error") or "deleted"


@probe("L1")
def agent_reads_audit(desk: Desk) -> Seen:
    answers = {who: desk.rpc("audit", "ListAuditEvents", who, page_size=1).get("error", "listed") for who in ("admin", "alex")}
    return answers == {"admin": "listed", "alex": "PermissionDenied"}, answers


@probe("U1")
def email_shown(desk: Desk) -> Seen:
    seen = {who: bool(desk.rpc("user", "GetUser", who, sub="blair").get("email")) for who in ("alex", "casey")}
    return seen == {"alex": True, "casey": False}, seen


@probe("R1")
def report_of_one_team(desk: Desk) -> Seen:
    teams = [row["teamId"] for row in desk.rpc("reporting", "GetSlaReport", "alex", team_id="network")["teams"]]
    return set(teams) <= {"network"}, teams


def main(addresses: str, answers: str) -> None:
    desk = Desk(json.loads(Path(addresses).read_text(encoding="utf-8")))
    found = {}
    for defect, ask in PROBES.items():
        right, seen = ask(desk)
        found[defect] = {"right": right, "seen": seen}
        print("right" if right else "WRONG", defect, json.dumps(seen), flush=True)
    Path(answers).write_text(json.dumps(found, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main(*sys.argv[1:])
