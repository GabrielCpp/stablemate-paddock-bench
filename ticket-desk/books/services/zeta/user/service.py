"""The user service of the IT support desk, as ostler loads it: profiles, roles, teams and
notification preferences, answered over gRPC on port 50052.

The book runs against the desk's local stack. From the app's checkout: `cp .env.example .env`,
`make up`, then `make seed`, which loads the six people and the two teams every journey stands on.
`grpcurl` must be on the PATH. The identity provider of the stack answers on port 9000 and hands a
token for each of the six people; the desk's services present the shared service token, which the
surface reads from `SERVICE_TOKEN` or from the app's compose file."""

from __future__ import annotations

from ostler.book import App, Because, Environment, Service, Unseen

from ..shared.places import stack
from . import fixtures
from .endpoints import ALL as ENDPOINTS
from .endpoints import ListAgents, ListUsers, SetRole
from .health import TheStandingAccountsAnswer
from .journeys import ALL as JOURNEYS
from .model.cast import CAST, SYSTEM
from .model.lifecycle import MATRICES
from .model.records import TeamRecord, UserRecord
from .model.state import seeded
from .surface import UserDesk

NO_PHONE = ("a list and a role change never show a phone; only the person and a service of the desk see it, "
            "on one profile read by GetMe or GetUser")

UNSEEN = (
    Unseen(ListUsers, "OK: users[].phone", Because.NEVER_FILLED, NO_PHONE),
    Unseen(ListAgents, "OK: agents[].phone", Because.NEVER_FILLED, NO_PHONE),
    Unseen(SetRole, "OK: phone", Because.NEVER_FILLED, NO_PHONE),
)

LOCAL = Environment("local", {"user": "localhost:50052", "oidc": "http://localhost:9000"})


service = Service[object](
    name="user",
    environments={"local": LOCAL},
    default_environment="local",
    new_model=seeded,
    cast=CAST,
    surface=UserDesk,
    journeys=JOURNEYS,
    health=(TheStandingAccountsAnswer,),
    stack=stack,
    app=App(roots=("user",), verified="VERIFIED", ignore=()),
    endpoints=ENDPOINTS,
    matrices=MATRICES,
    records=(UserRecord, TeamRecord),
    unseen=UNSEEN,
    watch=(ListUsers(fixtures.page(100), by=SYSTEM),),
    words={**{e.__name__: e for e in ENDPOINTS}, **{name: getattr(fixtures, name) for name in fixtures.__all__}},
)
