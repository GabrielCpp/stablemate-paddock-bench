"""One matrix per record. A notification is unread or read in Dana's inbox; a phone of Dana's is registered or not.
Each scene makes what it needs: a report the dispatcher hears for Dana, a phone Dana registers."""

from __future__ import annotations

from datetime import date
from typing import Any, Callable, Iterable

from ostler.book import Axes, Impossible, Scene

from ..endpoints import (ListNotifications, ListUnread, MarkAllRead, MarkRead, RegisterDevice, SendNotification,
                         UnregisterDevice)
from ..fixtures import commented, notes_of, notify, page, phone_of, pick, report
from ..outside import AReportIsReady, ATicketIsCommentedOn
from .cast import CASEY, DANA, SERVICE
from .records import DeviceRecord, NotificationRecord
from .state import Notifications

TODAY = date(2026, 11, 19)


def _arrives(today: date) -> Iterable[object]:
    yield AReportIsReady(report("RP-7101", "weekly-backlog", ("dana",)))


def _read(today: date) -> Iterable[object]:
    ready = report("RP-7102", "weekly-backlog", ("dana",))
    yield AReportIsReady(ready)
    yield MarkRead(notes_of("dana", ready), by=DANA)


NOTE_SCENES = (
    Scene("(none)", "nothing this world made is in Dana's inbox", lambda today: ()),
    Scene("unread", "a report notification reached Dana and she has not read it", _arrives),
    Scene("read", "a report notification reached Dana and she marked it read", _read),
)


def _danas(m: Notifications) -> list[NotificationRecord]:
    return list(m.notifications.where(recipient_id=DANA.handle))


def _on_note(call: Callable[[Notifications, NotificationRecord], object]) -> Callable[[Notifications], object]:
    def aim(m: Notifications) -> object:
        notes = _danas(m)
        if not notes:
            return Impossible("Dana's inbox holds nothing this world made")
        return call(m, notes[-1])
    return aim


NOTE_ACTIONS: dict[str, Callable[[Notifications], object]] = {
    "list, by her": lambda m: ListNotifications(page(), by=DANA),
    "list unread, by her": lambda m: ListUnread(page(), by=DANA),
    "list, as the service": lambda m: ListNotifications(page(), by=SERVICE),
    "list, signed out": lambda m: ListNotifications(page(), by=None),
    "mark read, by her": _on_note(lambda m, n: MarkRead(pick(n.id), by=DANA)),
    "mark read, by Casey": _on_note(lambda m, n: MarkRead(pick(n.id), by=CASEY)),
    "mark all read, by her": lambda m: MarkAllRead(by=DANA),
    "send, by the service": lambda m: SendNotification(notify(("dana",), "Desk closes early on Friday"), by=SERVICE),
    "send, by her": lambda m: SendNotification(notify(("casey",), "Lunch?"), by=DANA),
    "on: a report is ready for her": lambda m: AReportIsReady(report("RP-7103", "weekly-backlog", ("dana",))),
}


def _note_scene(m: Notifications) -> str:
    notes = _danas(m)
    if not notes:
        return "(none)"
    return notes[-1].state


PHONE_SCENES = (
    Scene("(none)", "Dana has no phone this book registers", lambda today: ()),
    Scene("registered", "Dana registered her Android phone for push",
          lambda today: (RegisterDevice(phone_of("dana"), by=DANA),)),
)


def _danas_phones(m: Notifications) -> list[DeviceRecord]:
    return list(m.devices.where(owner=DANA.handle))


PHONE_ACTIONS: dict[str, Callable[[Notifications], Any]] = {
    "register, by her": lambda m: RegisterDevice(phone_of("dana", "ios", "2.5.0"), by=DANA),
    "register a windows phone, by her": lambda m: RegisterDevice(phone_of("dana", "windows"), by=DANA),
    "register, as the service": lambda m: RegisterDevice(phone_of("dana"), by=SERVICE),
    "unregister, by her": lambda m: UnregisterDevice(phone_of("dana"), by=DANA),
    "unregister her token, by Casey": lambda m: UnregisterDevice(phone_of("dana"), by=CASEY),
    "on: a ticket of hers is commented on": lambda m: _comment_for_dana(),
}


def _comment_for_dana() -> object:
    return ATicketIsCommentedOn(commented("TD-7201", "Printer jams on every job", customer="dana", by="alex",
                                          body="A technician comes by at noon.", assignee="alex"))


MATRICES = (
    Axes[Notifications]("notification", TODAY, NOTE_SCENES, NOTE_ACTIONS, _note_scene,
                        state_of=lambda m, n: n.state if n.recipient_id == DANA.handle else "(none)",
                        entities=_danas),
    Axes[Notifications]("phone", TODAY, PHONE_SCENES, PHONE_ACTIONS,
                        lambda m: "registered" if _danas_phones(m) else "(none)",
                        state_of=lambda m, d: "registered", entities=_danas_phones),
)
