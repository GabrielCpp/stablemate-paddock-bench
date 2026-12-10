"""What the ticket service does. Each action says what it accepts, the rules it checks in the order the service checks
them, and what it reduces to.

Every write goes through one commit, `ticket/service/service.go::Service.commit`: the ticket is saved with a new
`updated_at` (unless the change is quiet), any comment the change carries is written beside it, and one history entry
is written per field whose stored text changed, fields in name order. The SLA state, the resolution time and the
bookkeeping keys are left out of the history."""

from __future__ import annotations

from dataclasses import replace
from typing import Any
from uuid import uuid4

from ostler.book import Action, Actor, Create, Show, Transaction, Update

from ...shared.accounts import person
from ..fixtures.query import Mine, Query, Search
from ..fixtures.requests import (ArticleLink, AssetLink, Assignment, Cancellation, Edit, Move, Note, Paging, SlaSync,
                                 Target, Watch, nested, ticket_of)
from ..fixtures.ticket import Ticket
from . import rules as r
from .records import (CANCELLED, CLOSED, CRITICAL, IN_PROGRESS, OPEN, PENDING_CUSTOMER, PRIORITIES, RESOLVED, TRIAGED,
                      CommentRecord, HistoryPage, CommentPage, HistoryRecord, Party, Sla, Summary, TicketPage, TicketRead,
                      TicketRecord, word)
from .state import Desk, page

SERVICE = "repo://zeta/ticket/service/service.go::"
QUERIES = "repo://zeta/ticket/service/queries.go::"
DOMAIN = "repo://zeta/ticket/domain/"
COMMIT = (SERVICE + "Service.commit", SERVICE + "ignored", "repo://zeta/ticket/store/store.go::Store.Save",
          "repo://zeta/ticket/store/store.go::Store.Get")
STAFF_TICKET = (SERVICE + "Service.staffTicket",)
READABLE = (SERVICE + "Service.readable", DOMAIN + "transitions.go::CanRead", DOMAIN + "transitions.go::IsParty",
            DOMAIN + "ticket.go::Ticket.IsWatcher")

HISTORY_FIELDS = ("article_ids", "asset_ids", "assignee_id", "attachment_ids", "category", "customer_id", "description",
                  "id", "priority", "status", "tags", "team_id", "title", "watcher_ids")
"""The stored attributes a change can move, in the order the history writes them: their names sorted."""


def text(t: TicketRecord, field: str) -> str:
    """A field's stored value as the history writes it, `internal/changes.Text`: an enum by its domain word, a list
    sorted and joined by commas, nothing for a value left out."""
    value = getattr(t, field)
    if isinstance(value, tuple):
        return ",".join(sorted(value))
    if field in ("category", "priority", "status"):
        return word(value)
    return value


def commit(s: Desk, before: TicketRecord, after: TicketRecord, actor: str, notes: tuple[CommentRecord, ...] = (),
           quiet: bool = False) -> tuple[TicketRecord, list[Any]]:
    """The ticket as saved and the changes the save writes: the ticket, its comments, its history."""
    saved = after if quiet else replace(after, touched=s.next_touch())
    changes: list[Any] = [Update(s.tickets, saved.id, saved)]
    seq = s.next_seq()
    for note in notes:
        changes.append(Create(s.comments, replace(note, seq=seq)))
        seq += 1
    for field in HISTORY_FIELDS:
        old, new = text(before, field), text(saved, field)
        if old != new:
            changes.append(Create(s.history, HistoryRecord(f"{saved.id}#{seq}", saved.id, field, old, new, actor, seq)))
            seq += 1
    return saved, changes


def ticket_in(a: Any, s: Desk) -> TicketRecord:
    return s.tickets[ticket_of(a.ticket_id)]


def party(sub: str) -> Party:
    """`server.party`: the sub and the name the user service gives it, or the sub when it knows nobody by it."""
    who = person(sub)
    return Party(sub, who.name if who and who.name else sub)


class CreateTicket(Action[Ticket, Desk]):
    accept = Ticket
    rules = (r.title_required, r.title_too_long, r.description_too_long, r.category_required, r.customer_priority,
             r.on_behalf_by_customer, r.on_behalf_unknown, r.asset_unknown_on_open)
    source = (SERVICE + "Service.Create", DOMAIN + "transitions.go::InitialStatus", DOMAIN + "transitions.go::CanChoosePriority",
              DOMAIN + "transitions.go::CanCreateOnBehalf", "repo://zeta/ticket/store/store.go::Store.Create",
              "repo://zeta/ticket/store/store.go::Store.NextID", "repo://zeta/ticket/app/container.go::assetChecker.Check")

    @staticmethod
    def reduce(a: Ticket, s: Desk, by: Actor | None) -> Transaction:
        a.set(id=str(uuid4()))
        caller = r.sub(by)
        for_someone = r.on_behalf(a, by)
        priority = r.chosen_priority(a)
        urgent = for_someone and r.staff(by) and priority == CRITICAL
        team = getattr(by, "team", "")
        touch = s.next_touch()
        record = TicketRecord(
            id=a.id or "", title=(a.title or "").strip(), description=a.description or "", category=a.category or "",
            priority=priority, status=IN_PROGRESS if urgent else OPEN,
            customer_id=a.on_behalf_of if for_someone else caller,
            assignee_id=caller if urgent else "", team_id=team if urgent else "",
            tags=tuple(a.tags or ()), asset_ids=tuple(a.asset_ids or ()), attachment_ids=tuple(a.attachment_ids or ()),
            touched=touch, born=touch,
        )
        return Transaction(Create(s.tickets, record))


class GetTicket(Action[Target, Desk]):
    accept = Target
    rules = (r.ticket_not_found, r.cannot_read)
    source = (SERVICE + "Service.Get", *READABLE)

    @staticmethod
    def reduce(a: Target, s: Desk, by: Actor | None) -> Show:
        t = ticket_in(a, s)
        return Show(TicketRead(t, party(t.customer_id), party(t.assignee_id) if t.assignee_id else None,
                               tuple(party(w) for w in t.watcher_ids)))


def by_update(t: TicketRecord) -> int:
    return -t.touched


def matches(q: Query, t: TicketRecord, today: Any) -> bool:
    """`domain.Filter.Matches`. The model keeps no creation time, so a creation bound before today keeps every ticket
    the run made and one after it keeps none."""
    if q.statuses and t.status not in q.statuses:
        return False
    if q.category and q.category != "TICKET_CATEGORY_UNSPECIFIED" and t.category != q.category:
        return False
    if q.priority and q.priority != "TICKET_PRIORITY_UNSPECIFIED" and t.priority != q.priority:
        return False
    if q.assignee_id and t.assignee_id != q.assignee_id:
        return False
    if q.team_id and t.team_id != q.team_id:
        return False
    if q.customer_id and t.customer_id != q.customer_id:
        return False
    if q.tag and q.tag not in t.tags:
        return False
    if q.created_after and q.created_after[:10] >= today.isoformat():
        return False
    if q.created_before and q.created_before[:10] <= today.isoformat():
        return False
    return True


def ordered(q: Query, tickets: list[TicketRecord]) -> list[TicketRecord]:
    """`domain.Sort`: newest change first unless the query sorts otherwise."""
    descending = bool(q.descending)
    if q.sort == "TICKET_SORT_CREATED":
        return sorted(tickets, key=lambda t: t.born, reverse=descending)
    if q.sort == "TICKET_SORT_UPDATED":
        return sorted(tickets, key=lambda t: t.touched, reverse=descending)
    if q.sort == "TICKET_SORT_PRIORITY":
        return sorted(sorted(tickets, key=by_update), key=lambda t: PRIORITIES.index(t.priority), reverse=descending)
    return sorted(tickets, key=by_update)


class ListTickets(Action[Query, Desk]):
    accept = Query
    rules = (r.agents_only, r.bad_page_token)
    source = (QUERIES + "Service.List", QUERIES + "Service.candidates", QUERIES + "Service.page",
              DOMAIN + "query.go::Filter.Matches", DOMAIN + "query.go::hasStatus", DOMAIN + "query.go::Sort",
              DOMAIN + "query.go::nextDue", DOMAIN + "ticket.go::Ticket.HasTag", "repo://zeta/ticket/store/store.go::Store.All",
              "repo://zeta/ticket/store/store.go::Store.ByIndex", "repo://zeta/ticket/store/store.go::Store.ByCustomer",
              "repo://zeta/ticket/store/store.go::Store.ByAssignee", "repo://zeta/ticket/store/store.go::Store.ByTeam",
              "repo://zeta/ticket/store/store.go::Store.ByStatus")

    @staticmethod
    def reduce(a: Query, s: Desk, by: Actor | None) -> Show:
        kept = ordered(a, [t for t in s.tickets if matches(a, t, s.today)])
        tickets, token = page(kept, a.page_size, a.page_token)
        return Show(TicketPage(tickets, token or ""))


class ListMyTickets(Action[Mine, Desk]):
    accept = Mine
    rules = (r.bad_page_token,)
    source = (QUERIES + "Service.ListMine", QUERIES + "Service.page", DOMAIN + "query.go::MineFirst",
              "repo://zeta/ticket/store/store.go::Store.ByCustomer")

    @staticmethod
    def reduce(a: Mine, s: Desk, by: Actor | None) -> Show:
        mine = sorted((t for t in s.tickets if t.customer_id == r.sub(by)), key=lambda t: (t.terminal, -t.touched))
        tickets, token = page(mine, a.page_size, a.page_token)
        return Show(TicketPage(tickets, token or ""))


class SearchTickets(Action[Search, Desk]):
    accept = Search
    rules = (r.agents_only, r.query_required, r.bad_page_token)
    source = (QUERIES + "Service.Search", QUERIES + "Service.page", DOMAIN + "query.go::RankSearch",
              DOMAIN + "ticket.go::Ticket.Matches", "repo://zeta/ticket/store/store.go::Store.All")

    @staticmethod
    def reduce(a: Search, s: Desk, by: Actor | None) -> Show:
        q = (a.query or "").strip().lower()
        found = sorted((t for t in s.tickets if not q or any(q == tag.lower() for tag in t.tags)), key=by_update)
        tickets, token = page(found, a.page_size, a.page_token)
        return Show(TicketPage(tickets, token or ""))


class UpdateTicket(Action[Edit, Desk]):
    accept = Edit
    rules = (r.mask_lists_nothing, r.agents_only, r.ticket_not_found, r.edit_title, r.edit_description, r.edit_category,
             r.edit_priority, r.edit_frozen_field)
    source = (SERVICE + "Service.Update", SERVICE + "nonEmptyFields", *STAFF_TICKET, *COMMIT)

    @staticmethod
    def reduce(a: Edit, s: Desk, by: Actor | None) -> Transaction:
        before = ticket_in(a, s)
        after = before
        for f in r.fields_of(a):
            if f == "title":
                after = replace(after, title=(a.title or "").strip())
            elif f == "description":
                after = replace(after, description=a.description or "")
            elif f == "category":
                after = replace(after, category=a.category or "")
            elif f == "priority":
                after = replace(after, priority=a.priority or "")
            elif f == "tags":
                after = replace(after, tags=tuple(a.tags or ()))
        saved, changes = commit(s, before, after, r.sub(by))
        return Transaction(*changes, says=(saved,))


class AssignTicket(Action[Assignment, Desk]):
    accept = Assignment
    rules = (r.agents_only, r.ticket_not_found, r.nothing_to_assign, r.assign_closed, r.assign_cancelled,
             r.assignee_unknown, r.assignee_not_agent)
    source = (SERVICE + "Service.Assign", *STAFF_TICKET, *COMMIT)

    @staticmethod
    def reduce(a: Assignment, s: Desk, by: Actor | None) -> Transaction:
        before = ticket_in(a, s)
        after = before
        if a.assignee_id:
            who = person(a.assignee_id)
            after = replace(after, assignee_id=a.assignee_id, team_id=who.team if who else "")
        if a.team_id:
            after = replace(after, team_id=a.team_id)
        if after.status == OPEN:
            after = replace(after, status=TRIAGED)
        saved, changes = commit(s, before, after, r.sub(by))
        return Transaction(*changes, says=(saved,))


class TransitionTicket(Action[Move, Desk]):
    accept = Move
    rules = (r.status_required, r.agents_only, r.ticket_not_found, *r.MOVES_REFUSED)
    source = (SERVICE + "Service.Transition", DOMAIN + "transitions.go::CanTransition", *STAFF_TICKET, *COMMIT,
              "repo://zeta/ticket/server/convert.go::statusFromProto")

    @staticmethod
    def reduce(a: Move, s: Desk, by: Actor | None) -> Transaction:
        before = ticket_in(a, s)
        text_ = (a.comment or "").strip()
        notes = (CommentRecord(str(uuid4()), before.id, r.sub(by), text_, False),) if text_ else ()
        saved, changes = commit(s, before, replace(before, status=a.to_status or ""), r.sub(by), notes)
        return Transaction(*changes, says=(saved,))


class ReopenTicket(Action[Target, Desk]):
    accept = Target
    rules = (r.ticket_not_found, r.cannot_read, r.only_the_customer_reopens, r.cannot_reopen)
    source = (SERVICE + "Service.Reopen", DOMAIN + "transitions.go::CanReopen", DOMAIN + "transitions.go::CanReopenTicket",
              *READABLE, *COMMIT)

    @staticmethod
    def reduce(a: Target, s: Desk, by: Actor | None) -> Transaction:
        before = ticket_in(a, s)
        saved, changes = commit(s, before, replace(before, status=OPEN), r.sub(by))
        return Transaction(*changes, says=(saved,))


class CancelTicket(Action[Cancellation, Desk]):
    accept = Cancellation
    rules = (r.agents_only, r.ticket_not_found, r.already_closed, r.already_cancelled)
    source = (SERVICE + "Service.Cancel", DOMAIN + "transitions.go::CanCancel", *STAFF_TICKET, *COMMIT)

    @staticmethod
    def reduce(a: Cancellation, s: Desk, by: Actor | None) -> Transaction:
        before = ticket_in(a, s)
        reason = (a.reason or "").strip()
        notes = (CommentRecord(str(uuid4()), before.id, r.sub(by), "Cancelled: " + reason, True),) if reason else ()
        saved, changes = commit(s, before, replace(before, status=CANCELLED), r.sub(by), notes)
        return Transaction(*changes, says=(saved,))


def mentions(body: str, author: str) -> tuple[str, ...]:
    """`Service.mentions`: each `@name` the user service knows, once, leaving out the author."""
    out: list[str] = []
    for name in r.MENTION.findall(body):
        who = person(name)
        if who is None or who.sub == author or who.sub in out:
            continue
        out.append(who.sub)
    return tuple(out)


class AddComment(Action[Note, Desk]):
    accept = Note
    rules = (r.ticket_not_found, r.cannot_read, r.cannot_comment, r.comment_required, r.comment_too_long,
             r.internal_by_customer, r.comment_closed, r.comment_cancelled)
    source = (SERVICE + "Service.AddComment", SERVICE + "Service.mentions", DOMAIN + "transitions.go::CanComment",
              DOMAIN + "transitions.go::CanPostInternal", DOMAIN + "transitions.go::AcceptsComments",
              DOMAIN + "transitions.go::ResumesOnCustomerReply", DOMAIN + "ticket.go::NewComment", DOMAIN + "ticket.go::With",
              *READABLE, *COMMIT)

    @staticmethod
    def reduce(a: Note, s: Desk, by: Actor | None) -> Transaction:
        before = ticket_in(a, s)
        body = (a.body or "").strip()
        note = CommentRecord(str(uuid4()), before.id, r.sub(by), body, bool(a.internal), tuple(a.attachment_ids or ()),
                             mentions(body, r.sub(by)))
        after = replace(before, status=IN_PROGRESS) if not r.staff(by) and before.status == PENDING_CUSTOMER else before
        written = replace(note, seq=s.next_seq())
        saved, changes = commit(s, before, after, r.sub(by), (note,))
        return Transaction(*changes, says=(written,))


class ListComments(Action[Paging, Desk]):
    accept = Paging
    rules = (r.ticket_not_found, r.cannot_read, r.bad_page_token)
    source = (SERVICE + "Service.Comments", DOMAIN + "transitions.go::CanSeeInternal", *READABLE,
              "repo://zeta/ticket/store/store.go::Store.Comments")

    @staticmethod
    def reduce(a: Paging, s: Desk, by: Actor | None) -> Show:
        tid = ticket_of(a.ticket_id)
        shown = sorted((c for c in s.comments if c.ticket_id == tid and (r.staff(by) or not c.internal)), key=lambda c: c.seq)
        comments, token = page(shown, a.page_size, a.page_token)
        return Show(CommentPage(comments, token))


class ListHistory(Action[Paging, Desk]):
    accept = Paging
    rules = (r.agents_only, r.ticket_not_found, r.bad_page_token)
    source = (SERVICE + "Service.History", *STAFF_TICKET, "repo://zeta/ticket/store/store.go::Store.History")

    @staticmethod
    def reduce(a: Paging, s: Desk, by: Actor | None) -> Show:
        tid = ticket_of(a.ticket_id)
        entries, token = page(sorted((h for h in s.history if h.ticket_id == tid), key=lambda h: h.seq), a.page_size, a.page_token)
        return Show(HistoryPage(entries, token))


class AddWatcher(Action[Watch, Desk]):
    accept = Watch
    rules = (r.ticket_not_found, r.cannot_read, r.cannot_manage_watchers, r.watcher_unknown)
    source = (SERVICE + "Service.AddWatcher", DOMAIN + "transitions.go::CanManageWatcher", DOMAIN + "ticket.go::With",
              *READABLE, *COMMIT)

    @staticmethod
    def reduce(a: Watch, s: Desk, by: Actor | None) -> Transaction:
        before = ticket_in(a, s)
        who = r.watcher_of(a, by)
        watchers = before.watcher_ids if who in before.watcher_ids else (*before.watcher_ids, who)
        saved, changes = commit(s, before, replace(before, watcher_ids=watchers), r.sub(by))
        return Transaction(*changes, says=(saved,))


class RemoveWatcher(Action[Watch, Desk]):
    accept = Watch
    rules = (r.ticket_not_found, r.cannot_read, r.cannot_manage_watchers)
    source = (SERVICE + "Service.RemoveWatcher", DOMAIN + "transitions.go::CanManageWatcher", DOMAIN + "ticket.go::Without",
              *READABLE, *COMMIT)

    @staticmethod
    def reduce(a: Watch, s: Desk, by: Actor | None) -> Transaction:
        before = ticket_in(a, s)
        who = r.watcher_of(a, by)
        saved, changes = commit(s, before, replace(before, watcher_ids=tuple(w for w in before.watcher_ids if w != who)), r.sub(by))
        return Transaction(*changes, says=(saved,))


class LinkAsset(Action[AssetLink, Desk]):
    accept = AssetLink
    rules = (r.agents_only, r.ticket_not_found, r.asset_unknown)
    source = (SERVICE + "Service.LinkAsset", "repo://zeta/ticket/app/container.go::assetChecker.Check", DOMAIN + "ticket.go::With",
              *STAFF_TICKET, *COMMIT)

    @staticmethod
    def reduce(a: AssetLink, s: Desk, by: Actor | None) -> Transaction:
        before = ticket_in(a, s)
        assets = before.asset_ids if a.asset_id in before.asset_ids else (*before.asset_ids, a.asset_id or "")
        saved, changes = commit(s, before, replace(before, asset_ids=assets), r.sub(by))
        return Transaction(*changes, says=(saved,))


class UnlinkAsset(Action[AssetLink, Desk]):
    accept = AssetLink
    rules = (r.agents_only, r.ticket_not_found)
    source = (SERVICE + "Service.UnlinkAsset", DOMAIN + "ticket.go::Without", *STAFF_TICKET, *COMMIT)

    @staticmethod
    def reduce(a: AssetLink, s: Desk, by: Actor | None) -> Transaction:
        before = ticket_in(a, s)
        saved, changes = commit(s, before, replace(before, asset_ids=tuple(x for x in before.asset_ids if x != a.asset_id)), r.sub(by))
        return Transaction(*changes, says=(saved,))


class LinkArticle(Action[ArticleLink, Desk]):
    accept = ArticleLink
    rules = (r.agents_only, r.ticket_not_found, r.article_required)
    source = (SERVICE + "Service.LinkArticle", DOMAIN + "ticket.go::With", *STAFF_TICKET, *COMMIT)

    @staticmethod
    def reduce(a: ArticleLink, s: Desk, by: Actor | None) -> Transaction:
        before = ticket_in(a, s)
        articles = before.article_ids if a.article_id in before.article_ids else (*before.article_ids, a.article_id or "")
        saved, changes = commit(s, before, replace(before, article_ids=articles), r.sub(by))
        return Transaction(*changes, says=(saved,))


class SyncSla(Action[SlaSync, Desk]):
    accept = SlaSync
    rules = (r.services_only, r.ticket_not_found)
    source = (SERVICE + "Service.SyncSla", "repo://zeta/ticket/server/convert.go::slaFromProto",
              "repo://zeta/ticket/server/convert.go::unstamp", *COMMIT)

    @staticmethod
    def reduce(a: SlaSync, s: Desk, by: Actor | None) -> Transaction:
        before = ticket_in(a, s)
        given = a.sla
        sla = Sla(nested(given, "response_due"), nested(given, "resolution_due"), bool(nested(given, "response_breached")),
                  bool(nested(given, "resolution_breached")), bool(nested(given, "paused")))
        saved, changes = commit(s, before, replace(before, sla=sla), r.sub(by), quiet=True)
        return Transaction(*changes, says=(saved,))


class ReadQueueSummary(Action[object, Desk]):
    rules = (r.agents_only,)
    source = (QUERIES + "Service.QueueSummary", DOMAIN + "query.go::Summarize", "repo://zeta/ticket/store/store.go::Store.All")

    @staticmethod
    def reduce(a: object, s: Desk, by: Actor | None) -> Show:
        return Show(Summary())


class AutoClose(Action[Target, Desk]):
    """The autoclose worker closes a ticket resolved three days ago and not reopened."""

    accept = Target
    clock = "three days pass after the ticket was resolved"
    source = ("repo://zeta/ticket/handlers/autoclose.go::AutoClose.Run", "repo://zeta/ticket/handlers/autoclose.go::NewAutoClose",
              SERVICE + "Service.AutoClose", "repo://zeta/ticket/app/container.go::Container.AutoClose", *COMMIT)

    @staticmethod
    def reduce(a: Target, s: Desk, by: Actor | None) -> Transaction:
        before = ticket_in(a, s)
        if before.status != RESOLVED:
            return Transaction()
        saved, changes = commit(s, before, replace(before, status=CLOSED), "svc:autoclose")
        return Transaction(*changes, says=(saved,))
