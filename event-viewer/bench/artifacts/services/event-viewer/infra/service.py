"""What AWS holds for the event viewer, as ostler loads it: the three deployments, the bus, the queues, the table and who
may use each. `ostler env up` in the repository applies `infra/` to the emulator."""

from __future__ import annotations

from ostler.book import App, Environment, Service, Stack, State

from .deployments import ViewerHandler, ViewerServer, WebServer
from .roles import HandlerRole, ServerRole, StarterRole
from .store import CompanyBus, DeadLetters, EventsQueue, EventsTable, EveryEvent
from .surface import Aws


class Nothing(State):
    """The platform keeps no record a play changes."""

    def rows(self) -> tuple[object, ...]:
        return ()


def stack(log_dir: str) -> Stack:
    return Stack((), log_dir)


service = Service[Nothing](
    name="infra",
    environments={"local": Environment("local", hosts={"aws": "ostler:"}), "prod": Environment("prod", hosts={})},
    default_environment="local",
    new_model=Nothing,
    surface=Aws,
    stack=stack,
    runtimes=(ViewerServer, ViewerHandler, WebServer),
    resources=(CompanyBus, EveryEvent, EventsQueue, DeadLetters, EventsTable, ServerRole, HandlerRole, StarterRole),
    app=App(roots=("infra",), verified="VERIFIED", ignore=("*/.terraform/*", "*/.terraform.lock.hcl")),
)
