"""The audit service, as ostler loads it. It answers gRPC on port 50058 of the `zeta` compose stack, and its ingest
takes the events of the `ticket-desk` bus off the `zeta-audit` queue. Bring the stack up from the app's root with
`docker compose up -d --wait`; the hosts below are the ports it publishes."""

from ostler.book import App, Because, Diverges, Environment, Service, Unseen

from ..shared.places import stack
from . import events, fixtures, outside
from .endpoints import ALL as ENDPOINTS
from .endpoints.audit import ExportAuditEvents, GetAuditEvent, ListAuditEvents
from .health import TheLogHearsTheBus
from .journeys import ALL as JOURNEYS
from .model.cast import CAST
from .model.lifecycle import MATRICES
from .model.records import AuditEventRecord
from .model.state import AuditLog
from .surface import AuditSurface

LOCAL = Environment("local", {"audit": "localhost:50058", "oidc": "http://localhost:9000", "bus": "http://localhost:4566"})

service = Service[AuditLog](
    name="audit",
    environments={"local": LOCAL},
    default_environment="local",
    new_model=AuditLog,
    cast=CAST,
    surface=AuditSurface,
    journeys=JOURNEYS,
    health=(TheLogHearsTheBus,),
    stack=stack,
    app=App(roots=("audit", "proto/audit"), verified="VERIFIED"),
    endpoints=ENDPOINTS,
    matrices=MATRICES,
    records=(AuditEventRecord,),
    outside=outside.ALL,
    events=events.ALL,
    watch=(),
    unseen=(
        Unseen(ExportAuditEvents, "inputs", Because.RUNTIME,
               "The call streams its answer, and a run plays no streaming call."),
        Unseen(ExportAuditEvents, "OK", Because.RUNTIME,
               "The call streams its answer, and a run plays no streaming call."),
        Unseen(ExportAuditEvents, "PERMISSION_DENIED", Because.RUNTIME,
               "The call streams its answer, and a run plays no streaming call."),
        Unseen(ExportAuditEvents, "UNAUTHENTICATED", Because.RUNTIME,
               "The call streams its answer, and a run plays no streaming call."),
        Unseen(ExportAuditEvents, "UNAVAILABLE", Because.RUNTIME,
               "The call streams its answer, and a run plays no streaming call."),
        Unseen(ListAuditEvents, "UNAVAILABLE", Because.OUTSIDE,
               "Only an outage of the user service, which says who the caller is, draws it."),
        Unseen(GetAuditEvent, "UNAVAILABLE", Because.OUTSIDE,
               "Only an outage of the user service, which says who the caller is, draws it."),
    ),
    diverges=(
        Diverges(ListAuditEvents, "object_id unknown",
                 why="The object id is a filter: an id no event is filed under lists nothing and is no error."),
    ),
    words={**{e.__name__: e for e in ENDPOINTS}, **{o.__name__: o for o in outside.ALL},
           **{name: getattr(fixtures, name) for name in fixtures.__all__}},
)
