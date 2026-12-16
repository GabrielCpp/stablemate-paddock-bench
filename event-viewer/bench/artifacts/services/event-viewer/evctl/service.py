"""evctl, as ostler loads it: the command-line tool beside the viewer. It stores nothing. It runs on this machine against
the stack `ostler env up` starts in the repository."""

from __future__ import annotations

from ostler.book import App, Because, Features, Service, Unseen

from ..shared.cast import ALICE
from ..shared.places import environments, stack
from ..viewer.model.dependencies import SIGN_IN
from .lifecycle import MATRICES
from .model import COMPANY_BUS, Prompt
from .send.command import Send
from .surface import evctl

service = Service[Prompt](
    name="evctl",
    languages=("en",),
    environments=environments("viewer", bus=COMPANY_BUS.name),
    default_environment="local",
    new_model=Prompt,
    surface=evctl,
    features=Features(__package__),
    stack=stack,
    cast=(ALICE,),
    matrices=MATRICES,
    unseen=(Unseen(Send, "1", Because.OUTSIDE, "only a bus that is down refuses an event the emulator would take"),),
    dependencies=(COMPANY_BUS, SIGN_IN),
    app=App(roots=("evctl",), verified="VERIFIED", ignore=("*_test.go", "*/go.mod", "*/go.sum")),
)
