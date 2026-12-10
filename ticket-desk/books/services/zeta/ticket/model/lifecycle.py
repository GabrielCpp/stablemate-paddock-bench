"""The lifecycle matrices. A ticket's rows are the statuses it passes through, each reached by Casey opening a ticket
and the desk moving it along; the columns aim one call at that ticket. Every scene ticket is filed under the minted tag
`desk`, so the queue and the search find it among everyone else's.

A comment's rows are what was said on Casey's open ticket; its columns read the conversation as each kind of reader."""

from __future__ import annotations

from datetime import date
from typing import Callable

from ostler.book import Axes, Impossible, Scene

from ..endpoints import (AddComment, AddWatcher, AssignTicket, CancelTicket, CreateTicket, GetQueueSummary, GetTicket,
                         LinkArticle, LinkAsset, ListComments, ListHistory, ListMyTickets, ListTickets, RemoveWatcher,
                         ReopenTicket, SearchTickets, SyncSla, TransitionTicket, UnlinkAsset, UpdateTicket)
from ..fixtures import (Mine, Ticket, article, asset, assign, cancel, comment, edit, filed_under, internal_note, move,
                        paging, search, sync, tagged, target, watch)
from .cast import ADMIN, ALEX, BLAIR, CASEY, DANA, MORGAN, SERVICE
from .records import (CANCELLED, CLOSED, IN_PROGRESS, OPEN, PENDING_CUSTOMER, RESOLVED, TRIAGED, CommentRecord,
                      TicketRecord, word)
from .state import Desk

TODAY = date(2026, 11, 19)
DESK = "desk"
TITLE = "Dock does not wake the second screen"


def scene_ticket() -> Ticket:
    """Casey's ticket names her dock and carries the photo she uploaded, so every answer about it shows its lists."""
    return tagged(DESK, title=TITLE, asset_ids=("AS-6",), attachment_ids=("AT-1",))


def _walk(*moves: str, cancelled: bool = False):
    def steps(today: date):
        t = scene_ticket()
        yield CreateTicket(t, by=CASEY)
        yield AddWatcher(watch(t, "morgan"), by=ALEX)
        yield LinkArticle(article(t, "KB-4"), by=ALEX)
        for to in moves:
            if to == TRIAGED:
                yield AssignTicket(assign(t, "alex"), by=ALEX)
            else:
                yield TransitionTicket(move(t, to), by=ALEX)
        if cancelled:
            yield CancelTicket(cancel(t), by=ALEX)
    return steps


TICKET_SCENES = (
    Scene("(none)", "the cell has opened no ticket", lambda today: ()),
    Scene("open", "Casey's ticket is open: nobody has taken it; Morgan follows it and Alex linked the dock article", _walk()),
    Scene("triaged", "Alex took Casey's ticket, so it is triaged and his", _walk(TRIAGED)),
    Scene("in_progress", "Alex is working Casey's ticket", _walk(TRIAGED, IN_PROGRESS)),
    Scene("pending_customer", "Alex waits on Casey's answer", _walk(TRIAGED, IN_PROGRESS, PENDING_CUSTOMER)),
    Scene("resolved", "Alex resolved Casey's ticket; she may still reopen it", _walk(TRIAGED, IN_PROGRESS, RESOLVED)),
    Scene("closed", "Casey's resolved ticket was closed", _walk(TRIAGED, IN_PROGRESS, RESOLVED, CLOSED)),
    Scene("cancelled", "Alex cancelled Casey's open ticket", _walk(cancelled=True)),
)


def ticket_of_scene(model: Desk) -> TicketRecord | None:
    """The ticket the scene is about: the first one the cell opened."""
    return next(iter(model.tickets), None)


def _on(build: Callable[[Desk, Ticket], object]) -> Callable[[Desk], object]:
    def aim(model: Desk) -> object:
        t = ticket_of_scene(model)
        return build(model, Ticket.of(t)) if t else Impossible("the cell has opened no ticket to aim at")
    return aim


def _on_unfinished(build: Callable[[Desk, Ticket], object]) -> Callable[[Desk], object]:
    def aim(model: Desk) -> object:
        t = ticket_of_scene(model)
        if t is None:
            return Impossible("the cell has opened no ticket to aim at")
        if t.terminal:
            return Impossible("Casey's own list puts every unfinished ticket of hers first, and the standing account "
                              "holds more of them than a page, so a finished one is past the page a cell can read")
        return build(model, Ticket.of(t))
    return aim


TICKET_ACTIONS: dict[str, Callable[[Desk], object]] = {
    "open another, as the customer": lambda m: CreateTicket(scene_ticket(), by=CASEY),
    "read, as the customer": _on(lambda m, t: GetTicket(target(t), by=CASEY)),
    "read, as another customer": _on(lambda m, t: GetTicket(target(t), by=DANA)),
    "read, as another team's agent": _on(lambda m, t: GetTicket(target(t), by=BLAIR)),
    "edit the title": _on(lambda m, t: UpdateTicket(edit(t, "title", title="Dock wakes only one screen"), by=ALEX)),
    "edit, as the customer": _on(lambda m, t: UpdateTicket(edit(t, "title", title="Please hurry"), by=CASEY)),
    "assign to Morgan": _on(lambda m, t: AssignTicket(assign(t, "morgan"), by=ALEX)),
    "route to the network team": _on(lambda m, t: AssignTicket(assign(t, team="network"), by=MORGAN)),
    "move to triaged": _on(lambda m, t: TransitionTicket(move(t, TRIAGED), by=ALEX)),
    "move to in progress": _on(lambda m, t: TransitionTicket(move(t, IN_PROGRESS), by=ALEX)),
    "move to pending customer, asking": _on(lambda m, t: TransitionTicket(move(t, PENDING_CUSTOMER, "Which dock model is it?"), by=ALEX)),
    "move to resolved": _on(lambda m, t: TransitionTicket(move(t, RESOLVED), by=ALEX)),
    "move to closed": _on(lambda m, t: TransitionTicket(move(t, CLOSED), by=ALEX)),
    "move to cancelled": _on(lambda m, t: TransitionTicket(move(t, CANCELLED), by=ALEX)),
    "move back to open": _on(lambda m, t: TransitionTicket(move(t, OPEN), by=ALEX)),
    "move, as the customer": _on(lambda m, t: TransitionTicket(move(t, CLOSED), by=CASEY)),
    "reopen, as the customer": _on(lambda m, t: ReopenTicket(target(t), by=CASEY)),
    "reopen, as an agent": _on(lambda m, t: ReopenTicket(target(t), by=ALEX)),
    "cancel, with a reason": _on(lambda m, t: CancelTicket(cancel(t, "Raised twice"), by=ALEX)),
    "comment, as the customer": _on(lambda m, t: AddComment(comment(t, "It is the USB-C dock. @alex"), by=CASEY)),
    "note, as an agent": _on(lambda m, t: AddComment(internal_note(t), by=ALEX)),
    "note, as the customer": _on(lambda m, t: AddComment(internal_note(t, "Just for the desk"), by=CASEY)),
    "comment, as another customer": _on(lambda m, t: AddComment(comment(t), by=DANA)),
    "list comments, as the customer": _on(lambda m, t: ListComments(paging(t), by=CASEY)),
    "list the history": _on(lambda m, t: ListHistory(paging(t), by=MORGAN)),
    "list the history, as the customer": _on(lambda m, t: ListHistory(paging(t), by=CASEY)),
    "add Dana as a watcher": _on(lambda m, t: AddWatcher(watch(t, "dana"), by=ALEX)),
    "watch it, as the customer": _on(lambda m, t: AddWatcher(watch(t), by=CASEY)),
    "add Dana, as the customer": _on(lambda m, t: AddWatcher(watch(t, "dana"), by=CASEY)),
    "remove Morgan as a watcher": _on(lambda m, t: RemoveWatcher(watch(t, "morgan"), by=ALEX)),
    "link an asset": _on(lambda m, t: LinkAsset(asset(t, "AS-7"), by=ALEX)),
    "unlink an asset": _on(lambda m, t: UnlinkAsset(asset(t, "AS-6"), by=ALEX)),
    "link an asset, as the customer": _on(lambda m, t: LinkAsset(asset(t, "AS-6"), by=CASEY)),
    "link an article": _on(lambda m, t: LinkArticle(article(t, "KB-2"), by=ALEX)),
    "sync the SLA clock": _on(lambda m, t: SyncSla(sync(t, response_due="2030-01-02T09:00:00Z", resolution_due="2030-01-04T09:00:00Z"), by=SERVICE)),
    "sync the SLA clock, as an agent": _on(lambda m, t: SyncSla(sync(t, paused=True), by=ALEX)),
    "list my tickets, as the customer": _on_unfinished(lambda m, t: ListMyTickets(Mine(), by=CASEY)),
    "list the queue under the tag": lambda m: ListTickets(filed_under(DESK), by=ALEX),
    "list the queue, as the customer": lambda m: ListTickets(filed_under(DESK), by=CASEY),
    "search the tag": lambda m: SearchTickets(search(DESK), by=BLAIR),
    "count the queue": lambda m: GetQueueSummary(by=ADMIN),
    "count the queue, as the customer": lambda m: GetQueueSummary(by=CASEY),
}


def ticket_scene(model: Desk) -> str:
    t = ticket_of_scene(model)
    return word(t.status) if t else "(none)"


def _talk(*notes: str):
    def steps(today: date):
        t = scene_ticket()
        yield CreateTicket(t, by=CASEY)
        for kind in notes:
            if kind == "internal":
                yield AddComment(internal_note(t), by=ALEX)
            else:
                yield AddComment(comment(t, "The second screen stays black."), by=CASEY)
    return steps


COMMENT_SCENES = (
    Scene("(none)", "Casey's open ticket has no comment", _talk()),
    Scene("public", "Casey said what is wrong on her ticket", _talk("public")),
    Scene("internal", "Alex left an internal note on Casey's ticket", _talk("internal")),
    Scene("both", "Casey commented and Alex left a note after", _talk("public", "internal")),
)


COMMENT_ACTIONS: dict[str, Callable[[Desk], object]] = {
    "read, as the customer": _on(lambda m, t: ListComments(paging(t), by=CASEY)),
    "read, as an agent": _on(lambda m, t: ListComments(paging(t), by=MORGAN)),
    "read a page of one, as an agent": _on(lambda m, t: ListComments(paging(t, 1), by=ALEX)),
    "read, as a stranger": _on(lambda m, t: ListComments(paging(t), by=DANA)),
}


def conversation_scene(model: Desk) -> str:
    said = list(model.comments)
    if not said:
        return "(none)"
    kinds = {"internal" if c.internal else "public" for c in said}
    return "both" if len(kinds) == 2 else kinds.pop()


MATRICES = (
    Axes[Desk]("ticket", TODAY, TICKET_SCENES, TICKET_ACTIONS, ticket_scene,
               state_of=lambda m, t: word(t.status) if isinstance(t, TicketRecord) else "(none)",
               entities=lambda m: m.tickets),
    Axes[Desk]("comment", TODAY, COMMENT_SCENES, COMMENT_ACTIONS, conversation_scene,
               state_of=lambda m, c: "internal" if isinstance(c, CommentRecord) and c.internal else "public",
               entities=lambda m: m.comments),
)
