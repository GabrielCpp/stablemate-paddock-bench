"""What the notifications service keeps: a row per notification a person received, and a row per phone a person
registered for push. The answers that are not records, a page of an inbox, a count and an event id, sit beside them."""

from __future__ import annotations

from dataclasses import dataclass
from typing import ClassVar

from ostler.book import Foreign

APP = "repo://zeta/notifications/"
SHARED = "repo://zeta/internal/"

USER = Foreign("User", owner="services.zeta.user", reads=("sub", "role", "phone"))
TEAM = Foreign("Team", owner="services.zeta.user", reads=("id", "lead_id"))
TICKET = Foreign("Ticket", owner="services.zeta.ticket", reads=("id",))
ASSET = Foreign("Asset", owner="services.zeta.asset", reads=("id",))
REPORT = Foreign("Report", owner="services.zeta.reporting", reads=("id",))


@dataclass(frozen=True)
class NotificationRecord:
    """One notification in its recipient's inbox. It arrives unread, and only its recipient can mark it read. No call
    removes it and no call changes anything else on it."""

    id: str
    recipient_id: str
    kind: str
    title: str
    body: str
    ticket_id: str
    asset_id: str
    channels: tuple[str, ...]
    read: bool
    created_at: str

    owned_by: ClassVar[str] = "recipient_id"
    source: ClassVar[tuple[str, ...]] = (
        APP + "domain/notification.go::NewNotification",
        APP + "domain/notification.go::NotificationID",
        APP + "domain/notification.go::UserPK",
        APP + "store/store.go::New",
        APP + "store/store.go::NotificationsSpec",
        APP + "store/store.go::Store.PutNotification",
        APP + "store/store.go::Store.Notifications",
        APP + "store/store.go::Store.NotificationsSince",
        APP + "store/store.go::Store.MarkRead",
        APP + "store/store.go::Store.Find",
        APP + "app/container.go::NewContainer",
        APP + "app/commands.go::NewRootCmd",
    )

    @property
    def state(self) -> str:
        return "read" if self.read else "unread"


@dataclass(frozen=True)
class DeviceRecord:
    """A phone a person registered for push, keyed by its owner and its push token. A person with at least one gets
    push on every kind their preferences allow; no call lists them."""

    key: str
    owner: str
    push_token: str
    platform: str
    app_version: str
    registered_at: str

    owned_by: ClassVar[str] = "owner"
    source: ClassVar[tuple[str, ...]] = (
        APP + "domain/notification.go::NewDevice",
        APP + "domain/notification.go::ValidPlatform",
        APP + "store/store.go::DevicesSpec",
        APP + "store/store.go::Store.PutDevice",
        APP + "store/store.go::Store.DeleteDevice",
        APP + "store/store.go::Store.Devices",
        APP + "app/seed.go::Container.Seed",
        APP + "app/commands.go::NewRootCmd",
    )


def device_key(owner: str, token: str) -> str:
    return f"{owner}|{token}"


class BusEvent:
    """An event on the bus, known to the book only by the id the bus gave it."""

    source: ClassVar[tuple[str, ...]] = (SHARED + "bus/bus.go::EventBridge.Publish",)


@dataclass(frozen=True)
class Inbox:
    """A page of a person's notifications, newest first."""

    notifications: tuple[NotificationRecord, ...]
    next_page_token: str


@dataclass(frozen=True)
class UnreadInbox:
    """A page of a person's unread notifications, newest first, with how many they have unread in all."""

    notifications: tuple[NotificationRecord, ...]
    next_page_token: str
    unread_count: int


@dataclass(frozen=True)
class Marked:
    """How many notifications a mark turned from unread to read."""

    marked: int


@dataclass(frozen=True)
class Requested:
    """The id the bus gave the notification.requested event a send published."""

    event_id: str
