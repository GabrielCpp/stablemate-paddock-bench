"""The ticket service, as ostler loads it. It answers gRPC on the address `places.HOSTS` names, behind the gate every
zeta service shares. Bring the stack up from the zeta repository with `make up` and `make seed`; the book starts
nothing itself."""

from ostler.book import App, Because, Diverges, Service, Unseen

from ..shared.places import LOCAL, stack
from . import fixtures
from .endpoints import (ALL as ENDPOINTS, AssignTicket, CreateTicket, GetTicket, LinkArticle, ListMyTickets, ListTickets,
                        RemoveWatcher, SearchTickets, UnlinkAsset, UpdateTicket)
from .health import TheDeskAnswers
from .journeys import ALL as JOURNEYS
from .model.cast import CAST
from .model.lifecycle import MATRICES
from .model.records import CommentRecord, HistoryRecord, TicketRecord
from .model.state import Desk
from .outside import ThreeDaysPassAfterResolution
from .surface import TicketSurface

GATE = ("Every call passes the same interceptor, internal/auth/interceptor.go, before any handler; GetTicket and "
        "ListMyTickets show its refusal.")
SLA_LATER = ("The SLA service writes the due times onto a ticket with SyncSla only once it hears the ticket was opened, "
             "after CreateTicket has answered; TheClockShowsOnEveryAnswer shows them on every later answer.")
UNSEEN = (
    *(Unseen(e, "UNAUTHENTICATED", Because.SHARED_GATE, GATE) for e in ENDPOINTS if e not in (GetTicket, ListMyTickets)),
    *(Unseen(CreateTicket, "OK: sla." + due, Because.OUTSIDE, SLA_LATER) for due in ("response_due", "resolution_due")),
    Unseen(CreateTicket, "OK: watcher_ids", Because.NEVER_FILLED, "A ticket is opened with no watcher; AddWatcher adds them."),
    Unseen(CreateTicket, "OK: article_ids", Because.NEVER_FILLED, "A ticket is opened with no article; LinkArticle links them."),
)

service = Service[Desk](
    name="ticket",
    environments={"local": LOCAL},
    default_environment="local",
    new_model=Desk,
    cast=CAST,
    surface=TicketSurface,
    journeys=JOURNEYS,
    health=(TheDeskAnswers,),
    stack=stack,
    app=App(roots=("ticket",), verified="VERIFIED", ignore=("*_test.go",)),
    endpoints=ENDPOINTS,
    matrices=MATRICES,
    records=(TicketRecord, CommentRecord, HistoryRecord),
    outside=(ThreeDaysPassAfterResolution,),
    unseen=UNSEEN,
    diverges=(
        Diverges(UpdateTicket, "description too long", why="An edit writes only the fields its mask names; a description the mask leaves out is never read, whatever its length."),
        Diverges(AssignTicket, "team_id unknown", why="The service routes a ticket to any team name it is given; it keeps no list of teams and asks the user service for none."),
        Diverges(AssignTicket, "team_id wrong kind", why="The service routes a ticket to any team name it is given; it keeps no list of teams and asks the user service for none."),
        Diverges(RemoveWatcher, "user_id unknown", why="Removing someone who never watched the ticket leaves its watchers as they were; the service asks nobody who they are."),
        Diverges(RemoveWatcher, "user_id wrong kind", why="Removing someone who never watched the ticket leaves its watchers as they were; the service asks nobody who they are."),
        Diverges(UnlinkAsset, "asset_id unknown", why="Taking off an asset the ticket never named leaves its assets as they were; the service does not ask the asset service."),
        Diverges(UnlinkAsset, "asset_id wrong kind", why="Taking off an asset the ticket never named leaves its assets as they were; the service does not ask the asset service."),
        Diverges(UnlinkAsset, "asset_id missing", why="Taking off an asset the ticket never named leaves its assets as they were; the service does not ask the asset service."),
        Diverges(LinkArticle, "article_id unknown", why="The service keeps any article id it is sent and does not ask the knowledge service whether the article exists."),
        Diverges(LinkArticle, "article_id wrong kind", why="The service keeps any article id it is sent and does not ask the knowledge service whether the article exists."),
        Diverges(ListTickets, "assignee_id unknown", why="The assignee is a filter: a sub that matches no ticket lists nothing."),
        Diverges(ListTickets, "team_id unknown", why="The team is a filter: a name that matches no ticket lists nothing."),
        Diverges(ListTickets, "customer_id unknown", why="The customer is a filter: a sub that matches no ticket lists nothing."),
        Diverges(ListTickets, "assignee_id wrong kind", why="The assignee is a filter: a value that names no person matches no ticket and lists nothing."),
        Diverges(ListTickets, "team_id wrong kind", why="The team is a filter: a value that names no team matches no ticket and lists nothing."),
        Diverges(ListTickets, "customer_id wrong kind", why="The customer is a filter: a value that names no person matches no ticket and lists nothing."),
        Diverges(SearchTickets, "query blank", why="The service checks that a query was sent before it trims it; a query of spaces trims to nothing, which every ticket matches."),
    ),
    words={**{e.__name__: e for e in ENDPOINTS}, **{name: getattr(fixtures, name) for name in fixtures.__all__}},
)
