"""Where the product runs: on this machine, in the stack `ostler env up` starts, and in production."""

from __future__ import annotations

import os

from ostler.book import Bus, Environment, Stack
from ostler.book.dependencies import LaunchDarkly

PRODUCTION = {"web": ("EVENT_VIEWER_WEB_URL", "https://event-viewer.example.com"),
              "viewer": ("EVENT_VIEWER_API_URL", "https://viewer.example.com")}


def environments(*services: str, bus: str) -> dict[str, Environment]:
    """The places a play can reach these services, with the sign-in service and the event bus of each."""
    return {
        "local": Environment("local", hosts={host: "ostler:" for host in (*services, "zeroauthy", "aws")}),
        "prod": Environment(
            "prod",
            hosts={**{name: os.environ.get(*PRODUCTION[name]) for name in services},
                   "sign-in": os.environ.get("EVENT_VIEWER_SIGN_IN_URL", "https://event-viewer.example.auth0.com")},
            delivery=Bus(bus, region=os.environ.get("AWS_REGION", "us-east-1")),
            flags=LaunchDarkly(project="event-viewer", environment="production"),
        ),
    }


def stack(log_dir: str) -> Stack:
    return Stack((), log_dir)
