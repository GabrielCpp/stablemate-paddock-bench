"""The notifications service of the zeta ticket desk, as ostler loads it.

It answers gRPC on port 50053 and keeps two tables: each person's notifications, and the phones people registered for
push. A person reads and marks their own inbox; another service asks for notifications with the service token. The
rows themselves are written by the dispatcher, a second process of the same binary that hears the `ticket-desk` bus.

The book plays the stack the zeta repo's compose file runs: `docker compose up -d --build` in the zeta checkout. That
stack holds the seed's six accounts, the identity provider on port 9000 that signs them in, the bus on port 4566 and
the user service the dispatcher asks for roles, phones, preferences and team leads. `grpcurl` must be on the PATH or in
~/go/bin."""

from __future__ import annotations

from ostler.book import App, Diverges, Environment, Service

from ..shared.places import stack
from . import fixtures
from .endpoints import ALL as ENDPOINTS
from .endpoints import ListNotifications, RegisterDevice, SendNotification, UnregisterDevice
from .events import EVENTS
from .fixtures import all_page
from .health import HEALTH
from .journeys import ALL as JOURNEYS
from .model.cast import CAST, READERS
from .model.lifecycle import MATRICES
from .model.records import BusEvent, DeviceRecord, NotificationRecord
from .model.state import Notifications, new_model
from .outside import OUTSIDE
from .surface import NotificationsSurface

LOCAL = Environment("local", {"notifications": "localhost:50053", "oidc": "http://localhost:9000",
                              "bus": "http://localhost:4566"})

CARRIED = "The service carries the id into the notification and checks it against nothing: an id no {} has is sent on as written."
WHITESPACE = ("The service checks only that the field is not empty, so text of spaces alone passes; DISAGREEMENTS.md "
              "entry {} keeps it.")

DIVERGES = (
    *(Diverges(SendNotification, f"{name} {kind}", why=CARRIED.format(owner))
      for name, owner in (("ticket_id", "ticket"), ("asset_id", "asset"), ("actor_id", "person"))
      for kind in ("unknown", "wrong kind")),
    Diverges(SendNotification, "kind blank", why=WHITESPACE.format(2)),
    Diverges(SendNotification, "title blank", why=WHITESPACE.format(2)),
    Diverges(RegisterDevice, "push_token blank", why=WHITESPACE.format(2)),
    Diverges(UnregisterDevice, "push_token blank", why=WHITESPACE.format(3)),
    Diverges(UnregisterDevice, "push_token missing",
             why="The service unregisters the caller's phone of an empty token, which none has, and answers OK; "
                 "DISAGREEMENTS.md entry 3 keeps it."),
)

WATCH = tuple(ListNotifications(all_page(), by=reader) for reader in READERS)

service = Service[Notifications](
    name="notifications",
    environments={"local": LOCAL},
    default_environment="local",
    new_model=new_model,
    surface=NotificationsSurface,
    journeys=JOURNEYS,
    health=HEALTH,
    stack=stack,
    endpoints=ENDPOINTS,
    matrices=MATRICES,
    watch=WATCH,
    cast=CAST,
    records=(NotificationRecord, DeviceRecord, BusEvent),
    outside=OUTSIDE,
    diverges=DIVERGES,
    events=EVENTS,
    app=App(
        roots=("notifications", "proto/notifications"),
        verified="VERIFIED",
        ignore=("*_test.go", "mocks/*", "*/testdata/*"),
    ),
    words={
        **{e.__name__: e for e in ENDPOINTS},
        **{o.__name__: o for o in OUTSIDE},
        **{name: getattr(fixtures, name) for name in fixtures.__all__},
        **{a.handle.upper(): a for a in CAST},
    },
)
