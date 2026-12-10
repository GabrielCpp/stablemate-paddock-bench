"""What a caller sends about a ticket that already exists. A factory takes the ticket's own fixture and reads the id
it learned when the service answered its creation, so a journey builds each request after the ticket was opened and
never writes an id; a request about a ticket nobody made takes a bare id."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Iterable

from ostler.book import Fixture

from .ticket import Ticket

FORWARD_MOVES = {
    "TICKET_STATUS_OPEN": ("TICKET_STATUS_TRIAGED", "TICKET_STATUS_IN_PROGRESS"),
    "TICKET_STATUS_TRIAGED": ("TICKET_STATUS_IN_PROGRESS", "TICKET_STATUS_PENDING_CUSTOMER"),
    "TICKET_STATUS_IN_PROGRESS": ("TICKET_STATUS_PENDING_CUSTOMER", "TICKET_STATUS_RESOLVED"),
    "TICKET_STATUS_PENDING_CUSTOMER": ("TICKET_STATUS_IN_PROGRESS", "TICKET_STATUS_RESOLVED"),
    "TICKET_STATUS_RESOLVED": ("TICKET_STATUS_CLOSED",),
}


def first_ticket(state: Any) -> str | None:
    """The ticket a walk aims a request at: the first one the state keeps."""
    record = next(iter(state.tickets), None)
    return record.id if record is not None else None


def ticket_of(value: Any) -> str:
    """The id a request names."""
    if isinstance(value, Fixture):
        return getattr(value, "id", None) or ""
    return value or ""


def id_of(t: "Ticket | str") -> str:
    """The id the ticket's fixture learned when its creation played, or the bare id given. A request built before the
    ticket was opened, as `check` builds every step without playing it, names no ticket yet."""
    if isinstance(t, Fixture):
        return getattr(t, "id", None) or ""
    return t


def nested(value: Any, name: str, default: Any = None) -> Any:
    """A field of a nested message, whether the request holds its fixture or the mapping the wire carried."""
    if value is None:
        return default
    if isinstance(value, dict):
        return value.get(name, default)
    return getattr(value, name, default)


def paths_of(mask: Any) -> tuple[str, ...] | None:
    """The paths an update_mask names, or None when no mask was sent."""
    if mask is None:
        return None
    return tuple(nested(mask, "paths", ()) or ())


@dataclass(eq=False)
class Target(Fixture):
    """GetTicket and ReopenTicket: the ticket and nothing else."""

    ticket_id: str | None = None

    @classmethod
    def examples(cls, state: Any, by: Any) -> Iterable["Target"]:
        if (t := first_ticket(state)) is not None:
            yield cls(ticket_id=t)

    def __str__(self) -> str:
        return str(self.ticket_id)


@dataclass(eq=False)
class Paging(Fixture):
    """ListComments and ListHistory: the ticket, and the page asked for."""

    ticket_id: str | None = None
    page_size: int | None = None
    page_token: str | None = None

    @classmethod
    def examples(cls, state: Any, by: Any) -> Iterable["Paging"]:
        if (t := first_ticket(state)) is not None:
            yield cls(ticket_id=t)

    def __str__(self) -> str:
        page = f" page of {self.page_size}" if self.page_size else ""
        return f"{self.ticket_id}{page}{' after a token' if self.page_token else ''}"


@dataclass(eq=False)
class Mask(Fixture):
    """The update_mask: the fields an UpdateTicket writes, as proto field names."""

    paths: tuple[str, ...] = ()

    def __str__(self) -> str:
        return ",".join(self.paths) or "(no fields)"


@dataclass(eq=False)
class Edit(Fixture):
    ticket_id: str | None = None
    title: str | None = None
    description: str | None = None
    category: str | None = None
    priority: str | None = None
    tags: tuple[str, ...] | None = None
    update_mask: Mask | None = None

    @classmethod
    def examples(cls, state: Any, by: Any) -> Iterable["Edit"]:
        if (t := first_ticket(state)) is not None:
            yield cls(ticket_id=t, title="Dock wakes only one screen", update_mask=Mask(paths=("title",)))

    def __str__(self) -> str:
        what = [k for k in ("title", "description", "category", "priority", "tags") if getattr(self, k) is not None]
        mask = f" mask {self.update_mask}" if self.update_mask is not None else ""
        return f"{self.ticket_id}: {', '.join(what) or 'nothing'}{mask}"


@dataclass(eq=False)
class Assignment(Fixture):
    ticket_id: str | None = None
    assignee_id: str | None = None
    team_id: str | None = None

    @classmethod
    def examples(cls, state: Any, by: Any) -> Iterable["Assignment"]:
        if (t := first_ticket(state)) is not None:
            yield cls(ticket_id=t, assignee_id="alex")

    def __str__(self) -> str:
        return f"{self.ticket_id} to {self.assignee_id or ''}{'/' + self.team_id if self.team_id else ''}"


@dataclass(eq=False)
class Move(Fixture):
    ticket_id: str | None = None
    to_status: str | None = None
    comment: str | None = None

    @classmethod
    def examples(cls, state: Any, by: Any) -> Iterable["Move"]:
        record = next(iter(state.tickets), None)
        if record is not None:
            for to in FORWARD_MOVES.get(record.status, ()):
                yield cls(ticket_id=record.id, to_status=to)

    def __str__(self) -> str:
        return f"{self.ticket_id} to {self.to_status}"


@dataclass(eq=False)
class Cancellation(Fixture):
    ticket_id: str | None = None
    reason: str | None = None

    @classmethod
    def examples(cls, state: Any, by: Any) -> Iterable["Cancellation"]:
        if (t := first_ticket(state)) is not None:
            yield cls(ticket_id=t)
            yield cls(ticket_id=t, reason="Raised twice")

    def __str__(self) -> str:
        return f"{self.ticket_id}{': ' + self.reason if self.reason else ''}"


@dataclass(eq=False)
class Note(Fixture):
    """AddComment: a comment, or an internal note when `internal` is set."""

    ticket_id: str | None = None
    body: str | None = None
    internal: bool | None = None
    attachment_ids: tuple[str, ...] | None = None

    @classmethod
    def examples(cls, state: Any, by: Any) -> Iterable["Note"]:
        if (t := first_ticket(state)) is not None:
            yield cls(ticket_id=t, body="It is the USB-C dock.")
            yield cls(ticket_id=t, body="Checked the logs.", internal=True)

    def __str__(self) -> str:
        return f"{'note' if self.internal else 'comment'} on {self.ticket_id}: {(self.body or '')[:30]!r}"


@dataclass(eq=False)
class Watch(Fixture):
    """AddWatcher and RemoveWatcher. A user left out is the caller."""

    ticket_id: str | None = None
    user_id: str | None = None

    @classmethod
    def examples(cls, state: Any, by: Any) -> Iterable["Watch"]:
        if (t := first_ticket(state)) is not None:
            yield cls(ticket_id=t, user_id="dana")

    def __str__(self) -> str:
        return f"{self.user_id or 'the caller'} on {self.ticket_id}"


@dataclass(eq=False)
class AssetLink(Fixture):
    ticket_id: str | None = None
    asset_id: str | None = None

    @classmethod
    def examples(cls, state: Any, by: Any) -> Iterable["AssetLink"]:
        if (t := first_ticket(state)) is not None:
            yield cls(ticket_id=t, asset_id="AS-6")

    def __str__(self) -> str:
        return f"{self.asset_id} on {self.ticket_id}"


@dataclass(eq=False)
class ArticleLink(Fixture):
    ticket_id: str | None = None
    article_id: str | None = None

    @classmethod
    def examples(cls, state: Any, by: Any) -> Iterable["ArticleLink"]:
        if (t := first_ticket(state)) is not None:
            yield cls(ticket_id=t, article_id="KB-2")

    def __str__(self) -> str:
        return f"{self.article_id} on {self.ticket_id}"


@dataclass(eq=False)
class SlaState(Fixture):
    response_due: str | None = None
    resolution_due: str | None = None
    response_breached: bool | None = None
    resolution_breached: bool | None = None
    paused: bool | None = None

    def __str__(self) -> str:
        return f"due {self.response_due or '-'} / {self.resolution_due or '-'}{' paused' if self.paused else ''}"


@dataclass(eq=False)
class SlaSync(Fixture):
    ticket_id: str | None = None
    sla: SlaState | None = None

    @classmethod
    def examples(cls, state: Any, by: Any) -> Iterable["SlaSync"]:
        if (t := first_ticket(state)) is not None:
            yield cls(ticket_id=t, sla=SlaState(response_due="2030-01-02T09:00:00Z", resolution_due="2030-01-04T09:00:00Z"))

    def __str__(self) -> str:
        return f"{self.ticket_id}: {self.sla}"


def target(t: Ticket | str) -> Target:
    return Target(ticket_id=id_of(t))


def paging(t: Ticket | str, size: int | None = None, token: str | None = None) -> Paging:
    return Paging(ticket_id=id_of(t), page_size=size, page_token=token)


def edit(t: Ticket | str, *paths: str, **fields: Any) -> Edit:
    """An edit of the fields given; with paths, an update_mask naming them."""
    return Edit(ticket_id=id_of(t), update_mask=Mask(paths=paths) if paths else None, **fields)


def assign(t: Ticket | str, assignee: str | None = None, team: str | None = None) -> Assignment:
    return Assignment(ticket_id=id_of(t), assignee_id=assignee, team_id=team)


def move(t: Ticket | str, to: str, comment: str | None = None) -> Move:
    return Move(ticket_id=id_of(t), to_status=to, comment=comment)


def cancel(t: Ticket | str, reason: str | None = None) -> Cancellation:
    return Cancellation(ticket_id=id_of(t), reason=reason)


def comment(t: Ticket | str, body: str = "Any news on this?", **fields: Any) -> Note:
    return Note(ticket_id=id_of(t), body=body, **fields)


def internal_note(t: Ticket | str, body: str = "Checked the logs, nothing yet.") -> Note:
    return Note(ticket_id=id_of(t), body=body, internal=True)


def watch(t: Ticket | str, user: str | None = None) -> Watch:
    return Watch(ticket_id=id_of(t), user_id=user)


def asset(t: Ticket | str, asset_id: str) -> AssetLink:
    return AssetLink(ticket_id=id_of(t), asset_id=asset_id)


def article(t: Ticket | str, article_id: str) -> ArticleLink:
    return ArticleLink(ticket_id=id_of(t), article_id=article_id)


def sync(t: Ticket | str, **sla: Any) -> SlaSync:
    return SlaSync(ticket_id=id_of(t), sla=SlaState(**sla))
