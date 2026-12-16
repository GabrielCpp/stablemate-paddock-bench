"""The viewer, as ostler loads it: the API and the queue handler over one store of events, two commands of one program.
`ostler env up` in the repository starts the stack: both commands, the AWS emulator that holds the bus, the sign-in
service and the flag stand-in."""

from __future__ import annotations

from ostler.book import App, Because, Features, Service, Unseen

from ..shared.cast import ALICE, VI
from ..shared.places import environments, stack
from .api.read_events.endpoint import ReadEvents
from .cli.handle.action import NO_QUEUE, OrderPlaced
from .cli.serve.action import NO_SIGN_IN
from .model.dependencies import COMPANY_BUS, SHOW_EVENT_DETAIL, SIGN_IN
from .model.lifecycle import MATRICES
from .model.records import EventRecord
from .model.state import EventLog
from .surface import Viewer

service = Service[EventLog](
    name="viewer",
    languages=("en",),
    environments=environments("viewer", bus=COMPANY_BUS.name),
    default_environment="local",
    new_model=EventLog,
    surface=Viewer,
    features=Features(__package__),
    stack=stack,
    cast=(ALICE, VI),
    matrices=MATRICES,
    unseen=(Unseen(ReadEvents, "200: detailUnavailable", Because.OUTSIDE,
                   "only an unreachable flag service sets it, and the stand-in answers for as long as the stack runs"),
            Unseen(ReadEvents, "502", Because.OUTSIDE, "only a store that is down gives it, and the emulator runs as long as the stack"),
            Unseen(NO_SIGN_IN, Because.RUNTIME, "the surface gives the program no setting, so it stops at the one before"),
            Unseen(NO_QUEUE, Because.RUNTIME, "the surface gives the program no setting, so it stops at the one before")),
    outside=(OrderPlaced,),
    records=(EventRecord,),
    dependencies=(SHOW_EVENT_DETAIL, COMPANY_BUS, SIGN_IN),
    app=App(roots=("viewer",), verified="VERIFIED", ignore=("*_test.go", "*/Dockerfile", "*/go.mod", "*/go.sum")),
)
