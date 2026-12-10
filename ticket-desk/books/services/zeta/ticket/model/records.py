"""What the ticket service keeps: a ticket, the comments on it and the history of its changes. Every value is held as
the wire shows it, an enum by its proto name, so a record compares with an answer field for field. The words the
service writes into a refusal or a history entry are the domain's lower-case names, read off the record by `word`.

A ticket's status is the state a caller tells apart: `GetTicket` reads it."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import ClassVar

STATUSES = ("TICKET_STATUS_OPEN", "TICKET_STATUS_TRIAGED", "TICKET_STATUS_IN_PROGRESS", "TICKET_STATUS_PENDING_CUSTOMER",
            "TICKET_STATUS_RESOLVED", "TICKET_STATUS_CLOSED", "TICKET_STATUS_CANCELLED")
CATEGORIES = ("TICKET_CATEGORY_HARDWARE", "TICKET_CATEGORY_SOFTWARE", "TICKET_CATEGORY_ACCESS", "TICKET_CATEGORY_NETWORK",
              "TICKET_CATEGORY_OTHER")
PRIORITIES = ("TICKET_PRIORITY_LOW", "TICKET_PRIORITY_NORMAL", "TICKET_PRIORITY_HIGH", "TICKET_PRIORITY_CRITICAL")
SORTS = ("TICKET_SORT_UNSPECIFIED", "TICKET_SORT_CREATED", "TICKET_SORT_UPDATED", "TICKET_SORT_PRIORITY", "TICKET_SORT_SLA_DUE")

OPEN, TRIAGED, IN_PROGRESS, PENDING_CUSTOMER, RESOLVED, CLOSED, CANCELLED = STATUSES
HARDWARE, SOFTWARE, ACCESS, NETWORK, OTHER = CATEGORIES
LOW, NORMAL, HIGH, CRITICAL = PRIORITIES
STATUS_UNSPECIFIED = "TICKET_STATUS_UNSPECIFIED"
CATEGORY_UNSPECIFIED = "TICKET_CATEGORY_UNSPECIFIED"
PRIORITY_UNSPECIFIED = "TICKET_PRIORITY_UNSPECIFIED"

TERMINAL = (CLOSED, CANCELLED)

FORWARD = {
    OPEN: (TRIAGED, IN_PROGRESS),
    TRIAGED: (IN_PROGRESS, PENDING_CUSTOMER),
    IN_PROGRESS: (PENDING_CUSTOMER, RESOLVED),
    PENDING_CUSTOMER: (IN_PROGRESS, RESOLVED),
    RESOLVED: (CLOSED,),
}
"""The moves an agent makes with TransitionTicket, `ticket/domain/transitions.go::forward`. Cancelling and reopening
have calls of their own."""


def word(value: str) -> str:
    """The domain's name for an enum value, as the service writes it in a message or a history entry:
    `TICKET_STATUS_PENDING_CUSTOMER` is `pending_customer`."""
    for prefix in ("TICKET_STATUS_", "TICKET_CATEGORY_", "TICKET_PRIORITY_"):
        if value.startswith(prefix):
            return value[len(prefix):].lower()
    return value


@dataclass(frozen=True)
class Tag:
    """A word a ticket is filed under. It is a kind of its own so a tag and the filter or search that finds it carry one
    minted value."""

    source: ClassVar[tuple[str, ...]] = ("repo://zeta/ticket/domain/ticket.go::Ticket.HasTag",)


@dataclass(frozen=True)
class Sla:
    """The SLA clock state the SLA service last handed the ticket with SyncSla. The ticket service only stores it."""

    response_due: str | None = None
    resolution_due: str | None = None
    response_breached: bool = False
    resolution_breached: bool = False
    paused: bool = False


@dataclass(frozen=True)
class TicketRecord:
    source: ClassVar[tuple[str, ...]] = ("repo://zeta/ticket/domain/ticket.go::Ticket", "repo://zeta/ticket/domain/ticket.go::Ticket.Reindex",
                                         "repo://zeta/ticket/domain/ticket.go::TicketPK", "repo://zeta/ticket/store/store.go::Spec",
                                         "repo://zeta/ticket/store/store.go::New", "repo://zeta/ticket/store/store.go::Store.Put",
                                         "repo://zeta/ticket/app/seed.go::Container.Seed", "repo://zeta/ticket/app/seed.go::latest",
                                         "repo://zeta/ticket/app/commands.go::NewRootCmd", "repo://zeta/ticket/app/commands.go::rows")

    id: str
    title: str
    description: str
    category: str
    priority: str
    status: str
    customer_id: str
    assignee_id: str = ""
    team_id: str = ""
    tags: tuple[str, ...] = ()
    watcher_ids: tuple[str, ...] = ()
    asset_ids: tuple[str, ...] = ()
    article_ids: tuple[str, ...] = ()
    attachment_ids: tuple[str, ...] = ()
    sla: Sla = field(default_factory=Sla)
    touched: int = 0
    """The order of the ticket's last change among the tickets the model keeps: the service's `updated_at`, which a
    quiet change (SyncSla) leaves alone."""
    born: int = 0
    """The order the ticket was made in: the service's `created_at`."""

    owned_by: ClassVar[str] = "customer_id"

    @property
    def terminal(self) -> bool:
        return self.status in TERMINAL

    def scene(self) -> str:
        return word(self.status)

    def __str__(self) -> str:
        return f"{self.title} [{self.id[:8]}] {word(self.status)}"


@dataclass(frozen=True)
class CommentRecord:
    source: ClassVar[tuple[str, ...]] = ("repo://zeta/ticket/domain/ticket.go::Comment", "repo://zeta/ticket/domain/ticket.go::NewComment",
                                         "repo://zeta/ticket/store/store.go::Store.PutComment")

    id: str
    ticket_id: str
    author_id: str
    body: str
    internal: bool
    attachment_ids: tuple[str, ...] = ()
    mentions: tuple[str, ...] = ()
    seq: int = 0

    def __str__(self) -> str:
        return f"{'note' if self.internal else 'comment'} by {self.author_id}: {self.body[:30]!r}"


@dataclass(frozen=True)
class HistoryRecord:
    """One field a change moved, as the service writes it: the attribute name, its text before and after, and who
    changed it. The service writes one entry per changed field, fields in name order."""

    source: ClassVar[tuple[str, ...]] = ("repo://zeta/ticket/domain/ticket.go::History", "repo://zeta/ticket/domain/ticket.go::NewHistory",
                                         "repo://zeta/ticket/store/store.go::Store.PutHistory", "repo://zeta/ticket/app/seed.go::Container.seedHistory")

    key: str
    ticket_id: str
    field: str
    from_: str
    to: str
    actor_id: str
    seq: int = 0

    def __str__(self) -> str:
        return f"{self.field}: {self.from_!r} -> {self.to!r} by {self.actor_id}"


@dataclass(frozen=True)
class Party:
    """A person a ticket names, with the name the user service gives the sub, or the sub when it knows nobody by it."""

    sub: str
    name: str


@dataclass(frozen=True)
class TicketRead:
    ticket: TicketRecord
    customer: Party
    assignee: Party | None
    watchers: tuple[Party, ...]


@dataclass(frozen=True)
class TicketPage:
    tickets: tuple[TicketRecord, ...]
    next_page_token: str = ""
    total: int = 0


@dataclass(frozen=True)
class CommentPage:
    comments: tuple[CommentRecord, ...]
    next_page_token: str | None = None


@dataclass(frozen=True)
class HistoryPage:
    entries: tuple[HistoryRecord, ...]
    next_page_token: str | None = None


@dataclass(frozen=True)
class Summary:
    """The queue's counts over every ticket the environment holds, which the book cannot know."""

    total: int = 0
    oldest_open_age_seconds: int = 0
