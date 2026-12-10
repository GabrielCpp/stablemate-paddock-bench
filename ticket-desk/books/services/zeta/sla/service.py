"""The SLA service, as ostler loads it. It answers gRPC on port 50055 of the `zeta` compose stack, and its `clock`
and `escalate` handlers take the events of the `ticket-desk` bus off the `zeta-sla` and `zeta-sla-escalate` queues.
Bring the stack up from the app's root with `make up` and `make seed`; the hosts below are the ports it publishes.
The ticket service, on 50051, is where the play opens and moves the tickets the SLA service hears of, and the local
AWS emulator on 4566 holds the bus and the service's table."""

from ostler.book import App, Because, Environment, Service, Unseen

from ..shared.places import stack
from . import events, fixtures, outside
from .endpoints import ALL as ENDPOINTS, ListAtRisk
from .health import TheClockStartsForANewTicket
from .journeys import ALL as JOURNEYS
from .model.cast import CAST
from .model.lifecycle import MATRICES
from .model.records import PolicyRecord, TicketSlaRecord
from .model.state import SlaDesk
from .surface import SlaApi

LOCAL = Environment("local", {"sla": "localhost:50055", "ticket": "localhost:50051", "oidc": "http://localhost:9000",
                              "aws": "http://localhost:4566"})

service = Service[SlaDesk](
    name="sla",
    environments={"local": LOCAL},
    default_environment="local",
    new_model=SlaDesk,
    cast=CAST,
    surface=SlaApi,
    journeys=JOURNEYS,
    health=(TheClockStartsForANewTicket,),
    stack=stack,
    endpoints=ENDPOINTS,
    matrices=MATRICES,
    records=(PolicyRecord, TicketSlaRecord),
    outside=outside.ALL,
    events=(events.TicketChanged, events.SlaBreached),
    watch=(),
    unseen=(
        Unseen(ListAtRisk, "OK: tickets[].sla.resolution.stopped_at", Because.NEVER_FILLED,
               "An entry is a running timer. A ticket whose resolution timer stopped has both timers stopped, so no "
               "timer of it is ever at risk."),
    ),
    app=App(roots=("sla", "proto/sla"), verified="VERIFIED"),
    words={**{e.__name__: e for e in ENDPOINTS}, **{o.__name__: o for o in outside.ALL},
           **{name: getattr(fixtures, name) for name in fixtures.__all__}},
)
