"""The web service, as ostler loads it: one server that gives the browser its page and the API the page asks. `ostler env
up` in the repository starts it with the viewer behind it."""

from __future__ import annotations

from dataclasses import replace

from ostler.book import App, Because, Features, Service, Unseen

from ..shared.cast import ALICE, VI
from ..shared.places import environments, stack
from ..viewer.model.dependencies import COMPANY_BUS, SIGN_IN
from .api.events.endpoint import ForwardEvents
from .lifecycle import MATRICES
from .model.dependencies import SHOW_EVENT_DETAIL
from .model.records import Page
from .surface import Web

service = Service[Page](
    name="web",
    languages=("en",),
    environments={name: replace(place, delivery=None)
                  for name, place in environments("web", "viewer", bus=COMPANY_BUS.name).items()},
    default_environment="local",
    new_model=Page,
    surface=Web,
    features=Features(__package__),
    stack=stack,
    cast=(ALICE, VI),
    matrices=MATRICES,
    unseen=(Unseen(ForwardEvents, "502", Because.OUTSIDE, "only a viewer that is down gives it, and it runs as long as the stack"),
            Unseen(ForwardEvents, "200: detailUnavailable", Because.OUTSIDE,
                   "only an unreachable flag service sets it, and the stand-in answers for as long as the stack runs")),
    dependencies=(SHOW_EVENT_DETAIL, SIGN_IN),
    app=App(roots=("web",), verified="VERIFIED",
            ignore=("*.test.js", "*/package.json", "*/package-lock.json", "*/Dockerfile", "*.config.js")),
)
