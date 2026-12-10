"""The attachment service, as ostler loads it. The stack is the zeta compose project, already running: the service
answers gRPC on 50057 and the identity provider signs a token for each standing account on 9000."""

import os

from ostler.book import App, Diverges, Environment, Service

from ..shared.places import stack
from . import fixtures
from .endpoints import ALL as ENDPOINTS, ListAttachments
from .events import EVENTS
from .health import TheDeskAnswers
from .journeys import ALL as JOURNEYS
from .model.cast import CAST
from .model.lifecycle import MATRICES
from .model.records import AttachmentRecord
from .model.state import Desk
from .outside import OUTSIDE
from .surface import AttachmentApi

LOCAL = Environment("local", {
    "attachment": os.environ.get("ATTACHMENT_API_ADDR", "localhost:50057"),
    "oidc": os.environ.get("OIDC_MOCK_URL", "http://localhost:9000"),
})

service = Service[Desk](
    name="attachment",
    environments={"local": LOCAL},
    default_environment="local",
    new_model=Desk,
    cast=CAST,
    surface=AttachmentApi,
    journeys=JOURNEYS,
    health=(TheDeskAnswers,),
    stack=stack,
    app=App(roots=("attachment", "proto/attachment"), verified="VERIFIED", ignore=("*_test.go",)),
    endpoints=ENDPOINTS,
    matrices=MATRICES,
    records=(AttachmentRecord,),
    outside=OUTSIDE,
    events=EVENTS,
    diverges=tuple(
        Diverges(ListAttachments, f"owner_id {kind}",
                 why="The owner is a filter. With ids given it is not read at all, and staff list any owner without a "
                     "check, so an owner that names nothing lists nothing.")
        for kind in ("unknown", "wrong kind")),
    words={**{e.__name__: e for e in ENDPOINTS}, **{name: getattr(fixtures, name) for name in fixtures.__all__}},
)
