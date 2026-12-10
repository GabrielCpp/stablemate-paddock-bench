"""One matrix: an event is recorded about an object of the scene's own, or nothing is. The columns are who asks and
how: by the object, by the actor, one event by its id, and the same object heard of again."""

from __future__ import annotations

from datetime import date
from typing import Any, Callable

from ostler.book import Axes, Impossible, Scene

from ..endpoints.audit import GetAuditEvent, ListAuditEvents
from ..fixtures.heard import profile_changed
from ..fixtures.names import moment, unique
from ..fixtures.queries import by_actor, key_of, of_object
from ..outside import UserChangeHeard
from .cast import ADMIN, ALEX, CASEY
from .records import AuditEventRecord
from .state import AuditLog

TODAY = date(2026, 11, 19)
UNISSUED = "bm90LWEtcGFnZQ"
NOTHING = "no event of the scene's object is recorded, so there is none to name"


def recorded(today: date):
    yield UserChangeHeard(profile_changed(unique("user"), unique("auditor"), moment(today, -2, 9), "phone", "+15550100001",
                                          "+15550100009"))


SCENES = (
    Scene("(none)", "no event is recorded about the scene's user", lambda today: ()),
    Scene("recorded", "a change to a user of the scene's own, by an actor of its own, is recorded", recorded),
)


def latest(m: AuditLog) -> AuditEventRecord | None:
    return list(m.events)[-1] if len(m.events) else None


def _on_event(call: Callable[[AuditLog, AuditEventRecord], Any]) -> Callable[[AuditLog], Any]:
    def aim(m: AuditLog) -> Any:
        event = latest(m)
        return Impossible(NOTHING) if event is None else call(m, event)
    return aim


def _object(m: AuditLog) -> str:
    event = latest(m)
    return event.object_id if event else unique("user")


def _heard_again(m: AuditLog) -> Any:
    return UserChangeHeard(profile_changed(_object(m), unique("auditor"), moment(m.today, -1, 9), "name", "Ada",
                                           "Ada Admin"))


ACTIONS = {
    "list its object's events, as the admin": lambda m: ListAuditEvents(of_object("user", _object(m)), by=ADMIN),
    "list its object's events, as an agent": lambda m: ListAuditEvents(of_object("user", _object(m)), by=ALEX),
    "list its object's events, as a customer": lambda m: ListAuditEvents(of_object("user", _object(m)), by=CASEY),
    "list its object's events, signed out": lambda m: ListAuditEvents(of_object("user", _object(m)), by=None),
    "list its actor's trail, as the admin": _on_event(lambda m, e: ListAuditEvents(by_actor(e.actor), by=ADMIN)),
    "list its object's events with a token the service never issued, as the admin": lambda m: ListAuditEvents(
        of_object("user", _object(m), page_token=UNISSUED), by=ADMIN),
    "read it, as the admin": _on_event(lambda m, e: GetAuditEvent(key_of(e), by=ADMIN)),
    "read it, as an agent": _on_event(lambda m, e: GetAuditEvent(key_of(e), by=ALEX)),
    "read it under another user, as the admin": _on_event(
        lambda m, e: GetAuditEvent(key_of(e).set(object_id=unique("another-user")), by=ADMIN)),
    "on: another change to its user is heard": _heard_again,
}


def told_apart(m: AuditLog) -> str:
    return "recorded" if len(m.events) else "(none)"


MATRICES = (
    Axes[AuditLog]("audit event", TODAY, SCENES, ACTIONS, told_apart,
                   state_of=lambda m, e: "recorded", entities=lambda m: m.events),
)
