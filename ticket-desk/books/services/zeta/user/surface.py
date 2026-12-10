"""The user service as a surface. Every step goes out through `grpcurl`. Each person signs in at the
stack's identity provider, which hands a token for any of the six accounts it knows; the desk's
services present the shared service token the stack's compose file gives every server.

The profiles and the two seeded teams are shared by everyone who uses the environment, and a cell
changes them: a role, a team, a lead, a notification choice. `restore()` puts them back before each
cell through the service's own calls, as a service of the desk, and leaves every other record as it
found it. It reads every profile with `ListUsers`, each seeded team with `GetTeam` and each person's
preferences with `GetPreferences`. It writes only what differs: a role with `SetRole`, a seeded
team's name and lead with `UpdateTeam`, its members with `SetTeamMembers`, and a person's choices
with `SetPreferences` as that person. A person the seed left in no team who was put in a cell's team
is taken out of it with `SetTeamMembers` on that team.

The first restore of a play writes every notification kind of every person at the defaults of their
seeded role. A kind once written stays written, and the service reads a written kind before the
defaults of the person's current role, so the model knows each person's preferences whatever role a
cell gives them.

The seeded teams keep the ids the seed wrote. A team a cell makes takes a name the run makes unique,
and the client is told the seeded ids after every reset so it reads them as written."""

from __future__ import annotations

import json
import os
import re
import shutil
import urllib.request
from datetime import date
from typing import Any

from ostler.book import Bearer, BookError, Environment, GrpcClient, GrpcSurface, Signed, checkout

from .endpoints import GetPreferences, ListUsers, SetPreferences, SetRole
from .fixtures import Choice, as_role, page, person, prefs
from .model.cast import PEOPLE, SEED_TEAMS, SEED_USERS, SYSTEM
from .model.records import KindPref, TeamRecord, preferences_view

SERVICE = "user.v1.UserService"


def service_token() -> str:
    """The token every server of the stack takes from a service of the desk: the environment's
    SERVICE_TOKEN, else the one the app's compose file gives its servers."""
    token = os.environ.get("SERVICE_TOKEN", "")
    if token:
        return token
    with open(os.path.join(checkout("zeta"), "docker-compose.yml")) as handle:
        found = re.search(r"^\s*SERVICE_TOKEN:\s*(\S+)\s*$", handle.read(), re.MULTILINE)
    if not found:
        raise BookError("no SERVICE_TOKEN in the environment or in the app's docker-compose.yml")
    return found.group(1)


def grpcurl() -> str:
    """The `grpcurl` on the PATH, else the one `go install` puts in the Go bin folder."""
    found = shutil.which("grpcurl")
    if found:
        return found
    installed = os.path.join(os.environ.get("GOBIN") or os.path.join(os.path.expanduser("~"), "go", "bin"), "grpcurl")
    return installed if os.path.exists(installed) else "grpcurl"


def field(body: dict[str, Any], name: str, default: Any = "") -> Any:
    """A field of a raw answer, under its proto name or its JSON name."""
    if name in body:
        return body[name]
    head, *rest = name.split("_")
    return body.get(head + "".join(part.title() for part in rest), default)


class UserDesk(GrpcSurface):
    name = "user"

    def __init__(self, environment: Environment):
        address = environment.address("user")
        super().__init__(GrpcClient(address, hosts={"user": address}, binary=grpcurl()))
        self.oidc = environment.address("oidc").rstrip("/")
        self.signed: dict[str, Signed] = {}
        for actor in PEOPLE:
            signed = Signed(lambda handle=actor.handle: self.token_of(handle))
            self.signed[actor.handle] = signed
            self.client.hold(actor, Bearer(), signed)
        self.service = service_token()
        self.client.hold(SYSTEM, Bearer(), self.service)
        self.written = False
        self.know_seeded_teams()

    def know_seeded_teams(self) -> None:
        """A seeded team's id is the one the seed wrote, not a name the run makes unique, so the client
        reads and sends it and its name as written. So is the empty id of a person in no team."""
        for value in (*(seeded.team_id for seeded in SEED_TEAMS), *(seeded.name for seeded in SEED_TEAMS), ""):
            self.client.ids.learn(TeamRecord, value, value)

    def reset(self) -> None:
        super().reset()
        self.know_seeded_teams()

    def token_of(self, handle: str) -> str:
        with urllib.request.urlopen(f"{self.oidc}/tokens/{handle}", timeout=10) as answer:
            return answer.read().decode().strip()

    def today(self) -> date:
        return date.today()

    def raw(self, method: str, body: dict[str, Any]) -> dict[str, Any]:
        """One call as a service of the desk, with the body written as is: a seeded team's id is sent as the seed wrote it."""
        status, raw = self.client.transport("POST", f"{self.client.base}/{SERVICE}/{method}",
                                            {"authorization": f"Bearer {self.service}"}, json.dumps(body).encode())
        if getattr(status, "name", status) not in ("OK", 200):
            raise BookError(f"{method} answered {status}: {raw.decode(errors='replace')}")
        return json.loads(raw) if raw else {}

    def restore(self) -> None:
        if not self.written:
            for seed in SEED_USERS:
                self.write_preferences(seed.sub, seed.prefs)
            self.written = True
        users = {u["sub"]: u for u in self.read_users()}
        for seed in SEED_USERS:
            if field(users.get(seed.sub, {}), "role") != seed.role:
                self.expect(SetRole(as_role(seed.sub, seed.role), by=SYSTEM))
        self.restore_teams(users)
        for seed in SEED_USERS:
            shown = self.expect(GetPreferences(person(seed.sub), by=SYSTEM))
            if not self.same_preferences(shown, seed):
                self.write_preferences(seed.sub, seed.prefs)

    def read_users(self) -> list[dict[str, Any]]:
        return list(self.expect(ListUsers(page(100), by=SYSTEM)).get("users") or [])

    def restore_teams(self, users: dict[str, dict[str, Any]]) -> None:
        for seed in SEED_USERS:
            current = users.get(seed.sub, {})
            team = field(current, "team_id")
            if seed.team_id or not team:
                continue
            held = self.raw("GetTeam", {"team_id": team})
            members = list(field(held, "member_ids", []) or [])
            if field(held, "lead_id") == seed.sub:
                stand_in = next(t.lead_id for t in SEED_TEAMS if t.lead_id != seed.sub)
                self.raw("UpdateTeam", {"team_id": team, "lead_id": stand_in})
                members = [stand_in]
            self.raw("SetTeamMembers", {"team_id": team, "member_ids": [m for m in members if m != seed.sub]})
        moved = any((field(users.get(s.sub, {}), "team_id"), bool(field(users.get(s.sub, {}), "is_team_lead", False)))
                    != (s.team_id, s.is_team_lead) for s in SEED_USERS)
        for seed in SEED_TEAMS:
            held = self.raw("GetTeam", {"team_id": seed.team_id})
            if field(held, "name") != seed.name or field(held, "lead_id") != seed.lead_id:
                self.raw("UpdateTeam", {"team_id": seed.team_id, "name": seed.name, "lead_id": seed.lead_id})
                moved = True
            if list(field(held, "member_ids", []) or []) != list(seed.member_ids):
                moved = True
        if moved:
            for seed in SEED_TEAMS:
                self.raw("SetTeamMembers", {"team_id": seed.team_id, "member_ids": list(seed.member_ids)})

    def same_preferences(self, shown: dict[str, Any], seed: Any) -> bool:
        want = preferences_view(seed)
        kinds = [(k.get("kind"), bool(k.get("push")), bool(k.get("sms")), bool(field(k, "in_app", False)))
                 for k in shown.get("kinds") or []]
        return (kinds == [(k.kind, k.push, k.sms, k.in_app) for k in want.kinds]
                and shown.get("locale") == want.locale and field(shown, "time_zone") == want.time_zone)

    def write_preferences(self, sub: str, kinds: tuple[KindPref, ...]) -> None:
        actor = next(a for a in PEOPLE if a.handle == sub)
        seed = next(s for s in SEED_USERS if s.sub == sub)
        choices = tuple(Choice(k.kind, k.push, k.sms) for k in kinds)
        self.expect(SetPreferences(prefs(*choices, locale=seed.locale, time_zone=seed.time_zone), by=actor))

    def expect(self, call: Any) -> dict[str, Any]:
        reply = call.send(self.client)
        if getattr(reply.status, "name", reply.status) not in ("OK", 200):
            raise BookError(f"{type(call).__name__} answered {reply.status}: {reply.body}")
        return reply.body or {}
