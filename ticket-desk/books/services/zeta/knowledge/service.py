"""The knowledge service of the ticket desk, as ostler loads it.

The stack is the desk's own compose project: from the zeta repository, `make up` starts every server, handler and
emulator, and `make seed` loads the sample accounts and articles. The book reaches the knowledge server over gRPC on
port 50056, signs its accounts in at the OIDC mock on port 9000, and hands ticket events to the knowledge queue of the
local AWS emulator on port 4566. `grpcurl` must be on PATH, or in ~/go/bin."""

import os

from ostler.book import App, Because, Environment, Service, Unseen

from ..shared.places import stack
from . import fixtures
from .delivery import KnowledgeQueue
from .endpoints import ALL as ENDPOINTS
from .events import EVENTS
from .health import TheDeskAnswers
from .journeys import ALL as JOURNEYS
from .model.cast import CAST
from .model.lifecycle import MATRICES
from .model.records import Account, ArticleRecord, RatingRecord, TicketLinkRecord, TicketRef, Topic
from .model.state import Knowledge, Serving
from .outside import OUTSIDE
from .surface import KnowledgeGrpc

LOCAL = Environment(
    "local",
    {
        "knowledge": os.environ.get("KNOWLEDGE_API_ADDR", "localhost:50056"),
        "oidc": os.environ.get("OIDC_MOCK_URL", "http://localhost:9000"),
    },
    delivery=KnowledgeQueue(os.environ.get("QUEUE_URL_KNOWLEDGE", "http://localhost:4566/000000000000/zeta-knowledge")),
)

APP = App(roots=("knowledge", "proto/knowledge"), verified="VERIFIED", ignore=("*_test.go", "mocks/*", "*/testdata/*"))

UNREACHED = ("the user service or the identity provider must stop answering, and the book shares both with every "
             "other service's play")

service = Service[Knowledge](
    name="knowledge",
    environments={"local": LOCAL},
    default_environment="local",
    new_model=lambda today: Serving(today),
    cast=CAST,
    surface=KnowledgeGrpc,
    journeys=JOURNEYS,
    health=(TheDeskAnswers,),
    stack=stack,
    app=APP,
    endpoints=ENDPOINTS,
    matrices=MATRICES,
    records=(ArticleRecord, RatingRecord, TicketLinkRecord, Topic, TicketRef, Account),
    events=EVENTS,
    outside=OUTSIDE,
    unseen=tuple(Unseen(e, "UNAVAILABLE", Because.OUTSIDE, UNREACHED) for e in ENDPOINTS),
    words={**{e.__name__: e for e in ENDPOINTS}, **{name: getattr(fixtures, name) for name in fixtures.__all__}},
)
