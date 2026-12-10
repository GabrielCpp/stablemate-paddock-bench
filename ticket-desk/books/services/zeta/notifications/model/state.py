"""The service's state: every notification in every inbox, and every phone registered for push. A new model holds the
one phone the stack's seed registers, Casey's, because the surface puts it back before every cell."""

from __future__ import annotations

from datetime import date

from ostler.book import Collection, Create, Index, State, Unique

from .cast import CASEY, SEEDED_TOKEN
from .records import DeviceRecord, NotificationRecord, device_key


class Notifications(State):
    notifications = Collection(NotificationRecord, Unique("id"), Index("recipient_id"))
    devices = Collection(DeviceRecord, Unique("key"), Index("owner"))

    def rows(self) -> tuple[object, ...]:
        return tuple(self.notifications)


SEEDED_PHONE = DeviceRecord(device_key(CASEY.handle, SEEDED_TOKEN), CASEY.handle, SEEDED_TOKEN, "android", "1.0.0", "")


def new_model(today: date) -> Notifications:
    model = Notifications(today)
    Create(model.devices, SEEDED_PHONE).apply(model)
    return model
