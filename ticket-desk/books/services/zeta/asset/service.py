"""The asset service, as ostler loads it: the IT inventory of laptops, monitors, phones,
peripherals and licences, answered over gRPC on port 50054 of the compose stack."""

from ostler.book import App, Because, Diverges, Environment, Service, Unseen

from ..shared.places import stack
from . import fixtures
from .endpoints import ALL as ENDPOINTS, CreateAsset, ListAssets, ListMyAssets, MarkInRepair, MarkRepaired, RetireAsset, UnassignAsset
from .health import TheInventoryAnswers
from .journeys import ALL as JOURNEYS
from .model.cast import CAST
from .model.lifecycle import MATRICES
from .model.records import AssetRecord, HistoryRecord
from .model.state import Inventory
from .surface import AssetApi

LOCAL = Environment("local", {"asset": "localhost:50054", "oidc": "http://localhost:9000"})

KINDS_OF_STRANGER = ("unknown", "wrong kind")
NO_TICKET_CHECK = "The service writes the ticket on the history as it was sent and asks the ticket service nothing."
A_FILTER = "The holder is a filter: a sub that holds nothing lists nothing, and the service asks the user service nothing."

UNSEEN = (
    Unseen(CreateAsset, "OK: holder_id", Because.NEVER_FILLED, "A new asset starts in stock, and nobody holds an asset in stock."),
    Unseen(RetireAsset, "OK: holder_id", Because.NEVER_FILLED, "Retiring an asset lets its holder go, so a retired asset is held by nobody."),
    Unseen(UnassignAsset, "OK: holder_id", Because.NEVER_FILLED, "Taking an asset back into stock lets its holder go."),
    Unseen(ListMyAssets, "OK: next_page_token", Because.NEVER_FILLED, "The service lists what the caller holds on one page and never issues a token for it."),
)

service = Service[Inventory](
    name="asset",
    environments={"local": LOCAL},
    default_environment="local",
    new_model=Inventory,
    cast=CAST,
    surface=AssetApi,
    journeys=JOURNEYS,
    health=(TheInventoryAnswers,),
    stack=stack,
    endpoints=ENDPOINTS,
    matrices=MATRICES,
    records=(AssetRecord, HistoryRecord),
    unseen=UNSEEN,
    diverges=(
        *(Diverges(ListAssets, f"holder_id {kind}", why=A_FILTER) for kind in KINDS_OF_STRANGER),
        *(Diverges(call, f"ticket_id {kind}", why=NO_TICKET_CHECK) for call in (MarkInRepair, MarkRepaired) for kind in KINDS_OF_STRANGER),
    ),
    app=App(roots=("asset",), verified="VERIFIED"),
    words={**{e.__name__: e for e in ENDPOINTS}, **{name: getattr(fixtures, name) for name in fixtures.__all__}},
)
