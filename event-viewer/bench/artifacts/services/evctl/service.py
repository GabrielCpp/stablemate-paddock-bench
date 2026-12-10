"""evctl, the event viewer's command line, as ostler loads it. It runs on this machine against the stack that
`ostler env up` brought up in the repository."""

from __future__ import annotations

from ostler.book import App, Because, Environment, Service, Stack, Unseen

from .commands import ALL, List, Send
from .journeys import ALL as JOURNEYS
from .model import Shell
from .model.dependencies import COMPANY_BUS, EVENTS_API
from .model.lifecycle import MATRICES
from .surface import EvctlCli

LOCAL = Environment("local", hosts={host: "ostler:" for host in ("api", "aws", "zeroauthy")})

service = Service[Shell](
    name="evctl",
    environments={"local": LOCAL},
    default_environment="local",
    new_model=Shell,
    surface=EvctlCli,
    journeys=JOURNEYS,
    stack=lambda log_dir: Stack((), log_dir),
    endpoints=ALL,
    matrices=MATRICES,
    watch=(),
    records=(),
    unseen=(Unseen(List, "1", Because.OUTSIDE, "only an events API that is down or refuses the token answers anything but 200"),
            Unseen(Send, "1", Because.OUTSIDE, "only a bus that is down refuses an event the emulator would take")),
    dependencies=(EVENTS_API, COMPANY_BUS),
    app=App(roots=("evctl",), verified="VERIFIED"),
)
