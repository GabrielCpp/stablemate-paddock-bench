"""The event viewer's API, as ostler loads it. `ostler env up` in the repository starts the stack: the API and its
queue handler, the AWS emulator that holds the bus, the sign-in service and the flag stand-in."""

from __future__ import annotations

import os

from ostler.book import App, Because, Bus, Environment, Service, Stack, Unseen
from ostler.book.dependencies import LaunchDarkly

from .cast import ALICE, VI
from .endpoints import ALL as ENDPOINTS
from .endpoints.events import ReadEvents
from .journeys import ALL as JOURNEYS
from .model.actions import OrderPlaced
from .model.dependencies import COMPANY_BUS, SHOW_EVENT_DETAIL, SIGN_IN
from .model.lifecycle import MATRICES
from .model.records import EventRecord
from .model.state import EventLog
from .screens import INTERACTIONS, SCREENS
from .surface import EventsApi

LOCAL = Environment(
    "local",
    hosts={host: "ostler:" for host in ("api", "web", "zeroauthy", "aws")},
)

SIGN_IN_URL = os.environ.get("EVENT_VIEWER_SIGN_IN_URL", "https://event-viewer.example.auth0.com")

PROD = Environment(
    "prod",
    hosts={"api": os.environ.get("EVENT_VIEWER_API_URL", "https://events.example.com"),
           "web": os.environ.get("EVENT_VIEWER_WEB_URL", "https://events.example.com"),
           "sign-in": SIGN_IN_URL},
    delivery=Bus(COMPANY_BUS.name, region=os.environ.get("AWS_REGION", "us-east-1")),
    flags=LaunchDarkly(project="event-viewer", environment="production"),
)


def stack(log_dir: str) -> Stack:
    return Stack((), log_dir)


service = Service[EventLog](
    name="events",
    languages=("en",),
    environments={"local": LOCAL, "prod": PROD},
    default_environment="local",
    new_model=EventLog,
    surface=EventsApi,
    journeys=JOURNEYS,
    stack=stack,
    endpoints=ENDPOINTS,
    screens=SCREENS,
    interactions=INTERACTIONS,
    cast=(ALICE, VI),
    matrices=MATRICES,
    unseen=(Unseen(ReadEvents, "200: detailUnavailable", Because.OUTSIDE,
                   "only an unreachable flag service sets it, and the stand-in answers for as long as the stack runs"),),
    outside=(OrderPlaced,),
    records=(EventRecord,),
    dependencies=(SHOW_EVENT_DETAIL, COMPANY_BUS, SIGN_IN),
    app=App(roots=("api", "handler"), verified="VERIFIED"),
)
