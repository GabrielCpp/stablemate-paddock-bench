"""The messages the ticket service sends and accepts, each declared once, under the proto file's field names
(`proto/ticket/v1/ticket.proto`)."""

from ostler.book import Bool, Enum, Field, Foreign, Id, Int, List, Map, Object, Str, Token

from ..model.records import CATEGORIES, PRIORITIES, SORTS, STATUSES, CommentRecord, HistoryRecord, Tag, TicketRecord

USER = Foreign("User", owner="services.zeta.user", reads=("sub", "name", "role", "team_id"))
ASSET = Foreign("Asset", owner="services.zeta.asset", reads=("id",))
TEAM = Foreign("Team", owner="services.zeta.user", reads=("id",))
ARTICLE = Foreign("Article", owner="services.zeta.knowledge", reads=("id",))

ENUM_STATUS = ("TICKET_STATUS_UNSPECIFIED", *STATUSES)
ENUM_CATEGORY = ("TICKET_CATEGORY_UNSPECIFIED", *CATEGORIES)
ENUM_PRIORITY = ("TICKET_PRIORITY_UNSPECIFIED", *PRIORITIES)

TICKET_ID = Id(TicketRecord, Str())
USER_ID = Id(USER.record, Str(), strangers="the user service names its people by a sub the book types, such as casey")
ASSET_ID = Id(ASSET.record, Str(), strangers="the asset service issues asset ids, AS-1 to AS-12 for the seeded ones")
TEAM_ID = Id(TEAM.record, Str(), strangers="the user service names its teams, such as workplace and network")
ARTICLE_ID = Id(ARTICLE.record, Str(), strangers="the knowledge service issues article ids; the ticket service keeps any id sent")
COMMENT_ID = Id(CommentRecord, Str(), strangers="a comment a move or a cancellation writes is never answered, so its id is read as the list shows it")
HISTORY_ID = Id(HistoryRecord, Str(), strangers="the service writes history as a side effect of a change and never answers an entry's id")
TAG = Id(Tag, Str(), minted="a cell finds its own tickets by a tag no other cell and no earlier run files under")
NOT_A_TOKEN = {"a token no page issued": "bm90LWEtdG9rZW4"}

STAMPED = "the service stamps its own clock, which the book cannot set"
FILLED_BY_SLA = ("the SLA service computes the clock from its own policies once it hears of the ticket, and writes it "
                 "back with SyncSla a moment after the call that changed the ticket")

SLA = Object(
    "SlaState",
    response_due=Field(Str(format="date-time"), nullable=True, does="when the first answer is due; null until the SLA service sets it"),
    resolution_due=Field(Str(format="date-time"), nullable=True, does="when the fix is due"),
    response_breached=Field(Bool()),
    resolution_breached=Field(Bool()),
    paused=Field(Bool(), does="the clock stops while the ticket waits on the customer"),
)

TICKET_FIELDS = dict(
    id=Field(TICKET_ID, does="TD-<n>, from a counter the service keeps"),
    title=Field(Str(max_len=200), does="trimmed"),
    description=Field(Str(max_len=8000)),
    category=Field(Enum(ENUM_CATEGORY)),
    priority=Field(Enum(ENUM_PRIORITY), does="normal when the opener chose none"),
    status=Field(Enum(ENUM_STATUS)),
    customer_id=Field(USER_ID, does="the sub of the person the ticket is for"),
    assignee_id=Field(USER_ID, does="empty until an agent takes it"),
    team_id=Field(TEAM_ID, does="the assignee's team, or the team it was routed to"),
    tags=Field(List(TAG)),
    watcher_ids=Field(List(USER_ID)),
    asset_ids=Field(List(ASSET_ID)),
    article_ids=Field(List(ARTICLE_ID)),
    attachment_ids=Field(List(Str())),
    created_at=Field(Str(format="date-time"), opaque=STAMPED),
    updated_at=Field(Str(format="date-time"), opaque=STAMPED),
)

TICKET = Object("Ticket", **TICKET_FIELDS, sla=Field(SLA, opaque=FILLED_BY_SLA))
SYNCED = Object("SyncedTicket", **TICKET_FIELDS, sla=Field(SLA, does="the clock state as the SLA service just handed it"))

PARTY = Object("Party", sub=Field(USER_ID), name=Field(Str(), does="the name the user service gives, or the sub when it knows nobody by it"))

TICKET_READ = Object(
    "GetTicketResponse",
    ticket=Field(TICKET),
    customer=Field(PARTY),
    assignee=Field(PARTY, nullable=True, does="null until the ticket has an assignee"),
    watchers=Field(List(PARTY)),
)

SHARED_LIST = ("the list spans every ticket the environment holds, which other people and earlier runs keep adding, so "
               "neither its count nor whether a next page exists can be known")

TICKET_PAGE = Object(
    "ListTicketsResponse",
    tickets=Field(List(TICKET), does="the cell's own tickets among them, in the order the call sorts"),
    next_page_token=Field(Str(), opaque=SHARED_LIST),
    total=Field(Int(), opaque=SHARED_LIST),
)

COMMENT = Object(
    "Comment",
    id=Field(COMMENT_ID, opaque="a time-ordered uuid the service draws; no call takes it back"),
    ticket_id=Field(TICKET_ID),
    author_id=Field(USER_ID),
    body=Field(Str(max_len=4000), does="trimmed"),
    internal=Field(Bool(), does="an internal note only staff read"),
    attachment_ids=Field(List(Str())),
    mentions=Field(List(USER_ID), does="each @name in the body the user service knows, once, without the author"),
    created_at=Field(Str(format="date-time"), opaque=STAMPED),
)

COMMENT_PAGE = Object(
    "ListCommentsResponse",
    comments=Field(List(COMMENT), does="oldest first; internal notes only for staff"),
    next_page_token=Field(Token("comments"), does="empty on the last page"),
)

HISTORY = Object(
    "HistoryEntry",
    id=Field(HISTORY_ID, opaque="the time of the change and the entry's place in it"),
    ticket_id=Field(TICKET_ID),
    field=Field(Str(), does="the stored attribute that changed"),
    **{"from": Field(Str(), reads="from_", does="its text before: an enum by its lower-case name, a list sorted and joined by commas"),
       "to": Field(Str(), does="its text after")},
    actor_id=Field(USER_ID, does="the sub of the caller who made the change, or the service's own name"),
    at=Field(Str(format="date-time"), opaque=STAMPED),
)

HISTORY_PAGE = Object(
    "ListHistoryResponse",
    entries=Field(List(HISTORY), does="oldest first, one entry per field a change moved"),
    next_page_token=Field(Token("history"), does="empty on the last page"),
)

QUEUE_COUNTS = "the queue counts every ticket in the environment, which other people and earlier runs keep adding"

SUMMARY = Object(
    "QueueSummary",
    total=Field(Int(), opaque=QUEUE_COUNTS),
    by_status=Field(Map(Int()), opaque=QUEUE_COUNTS),
    by_category=Field(Map(Int()), opaque=QUEUE_COUNTS),
    by_priority=Field(Map(Int()), opaque=QUEUE_COUNTS),
    by_team=Field(Map(Int()), opaque=QUEUE_COUNTS),
    oldest_open_age_seconds=Field(Int(), opaque=QUEUE_COUNTS),
)

OPEN_TICKET = Object(
    "CreateTicketRequest",
    title=Field(Str(max_len=200), does="trimmed; blank is refused"),
    description=Field(Str(max_len=8000), required=False),
    category=Field(Enum(ENUM_CATEGORY), does="required"),
    priority=Field(Enum(ENUM_PRIORITY), required=False, does="normal when left out; a customer may choose low or normal"),
    on_behalf_of=Field(USER_ID, required=False, does="an agent opens the ticket for this customer"),
    asset_ids=Field(List(ASSET_ID), required=False, does="each one is checked with the asset service"),
    attachment_ids=Field(List(Str()), required=False, does="kept as sent"),
    tags=Field(List(TAG), required=False),
)

BY_TICKET = Object("GetTicketRequest", ticket_id=Field(TICKET_ID))



def page_of_ticket(name: str, token: str) -> Object:
    return Object(
        name,
        ticket_id=Field(TICKET_ID),
        page_size=Field(Int(), required=False, does="25 when left out, at most 100"),
        page_token=Field(Token(token), required=False, does="the token the last page answered"),
    )


COMMENTS_ASKED = page_of_ticket("ListCommentsRequest", "comments")
HISTORY_ASKED = page_of_ticket("ListHistoryRequest", "history")

MASK = Object("FieldMask", paths=Field(List(Str()), does="proto field names: title, description, category, priority, tags"))

EDIT = Object(
    "UpdateTicketRequest",
    ticket_id=Field(TICKET_ID),
    title=Field(Str(max_len=200), required=False),
    description=Field(Str(max_len=8000), required=False),
    category=Field(Enum(ENUM_CATEGORY), required=False),
    priority=Field(Enum(ENUM_PRIORITY), required=False),
    tags=Field(List(TAG), required=False),
    update_mask=Field(MASK, required=False, does="the fields to write; left out, every field sent non-empty is written"),
)

ASSIGN = Object(
    "AssignTicketRequest",
    ticket_id=Field(TICKET_ID),
    assignee_id=Field(USER_ID, required=False, does="an agent; the ticket takes the agent's team"),
    team_id=Field(TEAM_ID, required=False, does="routes the ticket to a team, over the assignee's"),
)

MOVE = Object(
    "TransitionTicketRequest",
    ticket_id=Field(TICKET_ID),
    to_status=Field(Enum(ENUM_STATUS), does="required"),
    comment=Field(Str(classes={"a long account": "The dock was replaced. " * 300}), required=False,
                  does="written as a public comment by the agent when not blank, whatever its length"),
)

CANCEL = Object(
    "CancelTicketRequest",
    ticket_id=Field(TICKET_ID),
    reason=Field(Str(classes={"a sentence": "The customer bought a new dock."}), required=False,
                 does="written as an internal note, 'Cancelled: <reason>', when not blank"),
)

NOTE = Object(
    "AddCommentRequest",
    ticket_id=Field(TICKET_ID),
    body=Field(Str(max_len=4000), does="trimmed; blank is refused"),
    internal=Field(Bool(), required=False, does="an internal note, which only staff write and read"),
    attachment_ids=Field(List(Str()), required=False),
)

WATCH = Object(
    "WatcherRequest",
    ticket_id=Field(TICKET_ID),
    user_id=Field(USER_ID, required=False, does="the caller when left out"),
)

ASSET_LINK = Object("LinkAssetRequest", ticket_id=Field(TICKET_ID), asset_id=Field(ASSET_ID))
ARTICLE_LINK = Object("LinkArticleRequest", ticket_id=Field(TICKET_ID),
                      article_id=Field(ARTICLE_ID, does="any id; the service checks only that one was sent"))

SYNC = Object("SyncSlaRequest", ticket_id=Field(TICKET_ID), sla=Field(SLA, required=False, does="left out clears the clock"))

QUERY = Object(
    "ListTicketsRequest",
    statuses=Field(List(Enum(STATUSES)), required=False, does="any of these"),
    category=Field(Enum(ENUM_CATEGORY), required=False),
    priority=Field(Enum(ENUM_PRIORITY), required=False),
    assignee_id=Field(USER_ID, required=False),
    team_id=Field(TEAM_ID, required=False),
    tag=Field(TAG, required=False, does="tickets filed under exactly this tag"),
    customer_id=Field(USER_ID, required=False),
    created_after=Field(Str(format="date-time"), required=False),
    created_before=Field(Str(format="date-time"), required=False),
    sort=Field(Enum(SORTS), required=False, does="newest change first when left out"),
    descending=Field(Bool(), required=False),
    page_size=Field(Int(), required=False, does="25 when left out, at most 100"),
    page_token=Field(Str(classes=NOT_A_TOKEN), required=False),
)

MINE = Object("ListMyTicketsRequest", page_size=Field(Int(), required=False), page_token=Field(Str(classes=NOT_A_TOKEN), required=False))

SEARCH = Object(
    "SearchTicketsRequest",
    query=Field(TAG, does="matched against the id's start, the title, the description and the tags, case folded"),
    page_size=Field(Int(), required=False),
    page_token=Field(Str(classes=NOT_A_TOKEN), required=False),
)
