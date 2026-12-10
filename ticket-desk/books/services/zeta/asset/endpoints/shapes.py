"""Every message the asset service reads and answers, named as `asset/v1/asset.proto` names it."""

from ostler.book import Answer, Code, Enum, Field, Id, Int, List, Object, STATUS, Str, Token

from ..model.records import KINDS, STATUSES, AssetRecord, Label, HistoryRecord, Person, Place, TicketRef

SERIAL_IS_FOUND = "a search finds an asset by a part of its serial, so a serial only one play writes finds only that play's assets"
TAG_IS_UNIQUE = "a tag names one asset in the whole inventory, whatever its case, and the inventory is never wiped"
PLACE_IS_OURS = "a list filters on the place, so a place only one play uses lists only that play's assets"
A_PERSON = "a person's sub, which the user service issued; the book reads it as written"
SERVICE_CLOCK = "the service stamps it from its own clock"
A_TICKET = "a ticket id the ticket service issued; the asset service stores it and checks nothing of it"
UNBOUNDED = {"over 500 bytes": "x" * 600}

ASSET = Object(
    "Asset",
    id=Field(Id(AssetRecord, Str()), does="AS-<n>, from the service's counter"),
    tag=Field(Id(Label, Str(), minted=TAG_IS_UNIQUE), does="the label on the sticker, trimmed"),
    kind=Field(Enum(KINDS)),
    model=Field(Str()),
    serial=Field(Id(Label, Str(), minted=SERIAL_IS_FOUND)),
    status=Field(Enum(STATUSES)),
    holder_id=Field(Id(Person, Str(), strangers=A_PERSON), does="the sub of the person who holds it, empty when nobody does"),
    location=Field(Id(Place, Str(), minted=PLACE_IS_OURS)),
    purchase_date=Field(Str(format="date-time"), nullable=True, does="null when nobody wrote it"),
    warranty_end=Field(Str(format="date-time"), nullable=True, does="null when nobody wrote it"),
    notes=Field(Str()),
    created_at=Field(Str(format="date-time"), opaque=SERVICE_CLOCK),
    updated_at=Field(Str(format="date-time"), opaque=SERVICE_CLOCK, does="moves only when a change moved a field"),
)

ASSETS = Object(
    "ListAssetsResponse",
    assets=Field(List(ASSET), does="in the order of the tags"),
    next_page_token=Field(Token("assets"), does="empty on the last page"),
)

ENTRY = Object(
    "HistoryEntry",
    id=Field(Id(HistoryRecord, Str(), strangers="the service names an entry by the instant of its change"),
             opaque="the service names an entry by the instant of its change and its place in it"),
    asset_id=Field(Id(AssetRecord, Str())),
    field=Field(Str(), does="the stored name of the field the change moved"),
    to=Field(Str(), does="the field's new text: a status as stored, such as in_stock, and a time in RFC 3339"),
    actor_id=Field(Id(Person, Str(), strangers=A_PERSON), does="the sub of the staff member who made the change"),
    ticket_id=Field(Id(TicketRef, Str(), strangers=A_TICKET), does="the ticket a repair call named, empty for every other change"),
    at=Field(Str(format="date-time"), opaque=SERVICE_CLOCK),
    **{"from": Field(Str(), does="the field's text before the change, empty when it had none")},
)

HISTORY = Object(
    "ListAssetHistoryResponse",
    entries=Field(List(ENTRY), does="newest change first; within one change, the fields in reverse order of their names"),
    next_page_token=Field(Token("history"), does="empty on the last page"),
)

ASSET_ID = Field(Id(AssetRecord, Str()), does="the asset's id; one the service never issued is not found")
PAGE_SIZE = Field(Int(), required=False, does="25 when left out or not above 0, and at most 100")

NEW_ASSET = Object(
    "CreateAssetRequest",
    tag=Field(Id(Label, Str(), minted=TAG_IS_UNIQUE), does="required; the service trims it"),
    kind=Field(Enum(KINDS), does="required"),
    model=Field(Str(max_len=500), required=False),
    serial=Field(Id(Label, Str(), minted=SERIAL_IS_FOUND), required=False, does="no bound: the service checks nothing of it"),
    location=Field(Id(Place, Str(max_len=500), minted=PLACE_IS_OURS), required=False),
    purchase_date=Field(Str(format="date-time"), required=False, does="left out, the asset has none"),
    warranty_end=Field(Str(format="date-time"), required=False, does="left out, the asset has none"),
    notes=Field(Str(max_len=500), required=False),
)

GET_ASSET = Object("GetAssetRequest", asset_id=ASSET_ID)

EDIT = Object(
    "UpdateAssetRequest",
    asset_id=ASSET_ID,
    model=Field(Str(classes=UNBOUNDED), required=False, does="left out or empty, the model stays; no bound on an edit"),
    serial=Field(Id(Label, Str(), minted=SERIAL_IS_FOUND), required=False, does="left out or empty, the serial stays"),
    location=Field(Id(Place, Str(), minted=PLACE_IS_OURS), required=False, does="left out or empty, the place stays"),
    warranty_end=Field(Str(format="date-time"), required=False, does="left out, the warranty end stays"),
    notes=Field(Str(classes=UNBOUNDED), required=False, does="left out or empty, the notes stay; no bound on an edit"),
)

RETIRE = Object("RetireAssetRequest", asset_id=ASSET_ID,
                reason=Field(Str(classes=UNBOUNDED), required=False, does="written over the notes; left out, the notes stay"))

ASSIGN = Object("AssignAssetRequest", asset_id=ASSET_ID,
                holder_id=Field(Id(Person, Str(), strangers=A_PERSON), does="required; the user service must know the person"))

UNASSIGN = Object("UnassignAssetRequest", asset_id=ASSET_ID)

REPAIR = Object("RepairRequest", asset_id=ASSET_ID,
                ticket_id=Field(Id(TicketRef, Str(), strangers=A_TICKET), required=False,
                                 does="the ticket the repair is for, kept on the history; the service checks nothing of it"))

LIST = Object(
    "ListAssetsRequest",
    kind=Field(Enum(KINDS), required=False, does="left out, every kind"),
    status=Field(Enum(STATUSES), required=False, does="left out, every status"),
    holder_id=Field(Id(Person, Str(), strangers=A_PERSON), required=False, does="left out, held or not by anyone"),
    location=Field(Id(Place, Str(), minted=PLACE_IS_OURS), required=False,
                   does="a part of the location, in any case; left out, every place"),
    page_size=PAGE_SIZE,
    page_token=Field(Token("assets"), required=False, does="the token the last page gave; left out, the first page"),
)

SEARCH = Object(
    "SearchAssetsRequest",
    query=Field(Id(Label, Str(), minted=TAG_IS_UNIQUE), required=False,
                does="trimmed and in any case: a part of the tag or the serial, or the start of the model; left out, everything"),
    page_size=PAGE_SIZE,
    page_token=Field(Token("assets"), required=False, does="the token the last page gave; left out, the first page"),
)

HISTORY_PAGE = Object(
    "ListAssetHistoryRequest",
    asset_id=ASSET_ID,
    page_size=PAGE_SIZE,
    page_token=Field(Token("history"), required=False, does="the token the last page gave; left out, the first page"),
)

NOT_SIGNED_IN = Answer(Code.UNAUTHENTICATED, STATUS, "the call carries no bearer token")
STAFF_ONLY = Answer(Code.PERMISSION_DENIED, STATUS, "the caller is a customer, and the call is for agents")
NOT_FOUND = Answer(Code.NOT_FOUND, STATUS, "no asset has this id")
WRONG_STATUS = Answer(Code.FAILED_PRECONDITION, STATUS, "the asset's status does not allow the change")
BAD_TOKEN = Answer(Code.INVALID_ARGUMENT, STATUS, "the page token is not one the service gave")
