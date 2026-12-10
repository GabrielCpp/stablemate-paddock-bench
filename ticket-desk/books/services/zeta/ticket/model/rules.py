"""Why the ticket service says no. Each message is the service's, word for word; a name in braces is the request field
the service repeats. A message that repeats a stored value, such as the status a ticket is in, is one rule per value,
since a rule cannot read the store into its words.

The codes are the service's own mapping, `internal/grpcx/server.go::ToStatus`: an invalid request is INVALID_ARGUMENT,
a missing record NOT_FOUND, a state that forbids the move FAILED_PRECONDITION and a caller without the right
PERMISSION_DENIED."""

from __future__ import annotations

import re
from typing import Any

from ostler.book import Code, Rule

from ...shared.accounts import Account, person
from ..fixtures.query import Search
from ..fixtures.requests import ArticleLink, AssetLink, Assignment, Cancellation, Edit, Move, Note, Watch, paths_of, ticket_of
from ..fixtures.ticket import DESCRIPTION_MAX, TITLE_MAX, Ticket
from .records import (CANCELLED, CATEGORIES, CATEGORY_UNSPECIFIED, CLOSED, FORWARD, LOW, NORMAL, PRIORITIES,
                      PRIORITY_UNSPECIFIED, RESOLVED, STATUS_UNSPECIFIED, STATUSES, TicketRecord, word)
from .state import Desk, offset_of

COMMENT_MAX = 4000
KNOWN_ASSETS = frozenset(f"AS-{n}" for n in range(1, 13))
"""The assets the asset service seeds, `internal/seeddata.Assets`: AS-1 to AS-12. The asset service answers whether
one exists; the ticket service asks it before it links one."""

MENTION = re.compile(r"(?:^|\s)@([A-Za-z0-9._-]+)")


def staff(by: Any) -> bool:
    return isinstance(by, Account) and by.staff


def sub(by: Any) -> str:
    return by.sub if isinstance(by, Account) else ""


def found(a: Any, s: Desk) -> TicketRecord | None:
    tid = ticket_of(getattr(a, "ticket_id", None))
    return s.tickets[tid] if tid in s.tickets else None


def is_party(by: Any, t: TicketRecord) -> bool:
    """`domain.IsParty`: the customer, or the assignee once there is one."""
    return sub(by) != "" and (sub(by) == t.customer_id or sub(by) == t.assignee_id)


def may_read(by: Any, t: TicketRecord) -> bool:
    """`domain.CanRead`: staff, a party and a watcher."""
    return staff(by) or is_party(by, t) or sub(by) in t.watcher_ids


def _status_is(status: str):
    return lambda a, s, by: (t := found(a, s)) is not None and t.status == status


ticket_not_found = Rule[Any, Desk]("ticket {ticket_id} not found", lambda a, s, by: found(a, s) is None, Code.NOT_FOUND)
cannot_read = Rule[Any, Desk]("you cannot read ticket {ticket_id}",
                              lambda a, s, by: (t := found(a, s)) is not None and not may_read(by, t), Code.PERMISSION_DENIED,
                              why="A ticket is the customer's and the desk's: only staff, its customer, its assignee and the people it names as watchers read it.")
agents_only = Rule[Any, Desk]("this action is for agents", lambda a, s, by: not staff(by), Code.PERMISSION_DENIED,
                              why="Editing, assigning, moving, cancelling, linking and reading the whole queue are desk work; a customer speaks through comments.")

title_required = Rule[Ticket, Desk]("title is required", lambda a, s, by: not (a.title or "").strip(), Code.INVALID_ARGUMENT)
title_too_long = Rule[Ticket, Desk](f"title is longer than {TITLE_MAX} characters",
                                    lambda a, s, by: len((a.title or "").strip().encode()) > TITLE_MAX, Code.INVALID_ARGUMENT)
description_too_long = Rule[Ticket, Desk](f"description is longer than {DESCRIPTION_MAX} characters",
                                          lambda a, s, by: len((a.description or "").encode()) > DESCRIPTION_MAX, Code.INVALID_ARGUMENT)
category_required = Rule[Ticket, Desk]("category is required",
                                       lambda a, s, by: (a.category or CATEGORY_UNSPECIFIED) not in CATEGORIES, Code.INVALID_ARGUMENT,
                                       why="The category routes the ticket to a team and picks its SLA policy, so a ticket cannot exist without one.")


def chosen_priority(a: Any) -> str:
    """The priority a new ticket takes: the one sent, or normal when none was."""
    return a.priority if a.priority and a.priority != PRIORITY_UNSPECIFIED else NORMAL


def on_behalf(a: Ticket, by: Any) -> bool:
    """Whether the caller opens the ticket for someone else; naming oneself is opening it for oneself."""
    return bool(a.on_behalf_of) and a.on_behalf_of != sub(by)


customer_priority = Rule[Ticket, Desk]("customers may choose low or normal priority",
                                       lambda a, s, by: not staff(by) and chosen_priority(a) not in (LOW, NORMAL), Code.PERMISSION_DENIED,
                                       why="A customer cannot jump the queue; the desk raises a ticket's priority.")
on_behalf_by_customer = Rule[Ticket, Desk]("only agents create tickets on behalf of a customer",
                                           lambda a, s, by: on_behalf(a, by) and not staff(by), Code.PERMISSION_DENIED)
on_behalf_unknown = Rule[Ticket, Desk]("user {on_behalf_of} not found",
                                       lambda a, s, by: on_behalf(a, by) and staff(by) and person(a.on_behalf_of or "") is None, Code.NOT_FOUND,
                                       why="The service asks the user service for the customer, and passes its refusal on.")
UNKNOWN_ASSET = "AS-0"
asset_unknown_on_open = Rule[Ticket, Desk](f"asset {UNKNOWN_ASSET} not found",
                                           lambda a, s, by: next((x for x in (a.asset_ids or ()) if x not in KNOWN_ASSETS), None) == UNKNOWN_ASSET,
                                           Code.NOT_FOUND,
                                           why="Every asset a ticket names is checked with the asset service before the ticket is written.")

mask_lists_nothing = Rule[Edit, Desk]("update_mask lists no fields",
                                      lambda a, s, by: paths_of(a.update_mask) == (), Code.INVALID_ARGUMENT,
                                      why="A mask that names nothing is a mistake and not a request to write nothing, so the service refuses it before anything else.")


def fields_of(a: Edit) -> tuple[str, ...]:
    """The fields an edit writes: the mask's paths, or each field sent non-empty when no mask came."""
    paths = paths_of(a.update_mask)
    if paths:
        return paths
    out = []
    if a.title:
        out.append("title")
    if a.description:
        out.append("description")
    if a.category and a.category != CATEGORY_UNSPECIFIED:
        out.append("category")
    if a.priority and a.priority != PRIORITY_UNSPECIFIED:
        out.append("priority")
    if a.tags:
        out.append("tags")
    return tuple(out)


def first_bad_field(a: Edit) -> tuple[str, str] | None:
    """The first field of the edit the service refuses, with what is wrong with it, in the order the edit names them."""
    for f in fields_of(a):
        if f == "title":
            title = (a.title or "").strip()
            if not title or len(title.encode()) > TITLE_MAX:
                return ("title", f)
        elif f == "description":
            if len((a.description or "").encode()) > DESCRIPTION_MAX:
                return ("description", f)
        elif f == "category":
            if (a.category or "") not in CATEGORIES:
                return ("category", f)
        elif f == "priority":
            if (a.priority or "") not in PRIORITIES:
                return ("priority", f)
        elif f != "tags":
            return ("unknown", f)
    return None


def _bad(kind: str, path: str | None = None):
    return lambda a, s, by: (b := first_bad_field(a)) is not None and b[0] == kind and (path is None or b[1] == path)


edit_title = Rule[Edit, Desk](f"title must be 1 to {TITLE_MAX} characters", _bad("title"), Code.INVALID_ARGUMENT)
edit_description = Rule[Edit, Desk](f"description is longer than {DESCRIPTION_MAX} characters", _bad("description"), Code.INVALID_ARGUMENT)
edit_category = Rule[Edit, Desk]("category is required", _bad("category"), Code.INVALID_ARGUMENT,
                                 why="A mask that names the category writes it, and a ticket cannot lose its category.")
edit_priority = Rule[Edit, Desk]("priority is required", _bad("priority"), Code.INVALID_ARGUMENT)
FROZEN_FIELD = "status"
edit_frozen_field = Rule[Edit, Desk](f'field "{FROZEN_FIELD}" cannot be updated', _bad("unknown", FROZEN_FIELD), Code.INVALID_ARGUMENT,
                                     why="Status moves only through TransitionTicket, ReopenTicket and CancelTicket, which keep the lifecycle; an edit writes what the problem is and nothing else.")

nothing_to_assign = Rule[Assignment, Desk]("an assignee or a team is required",
                                           lambda a, s, by: not a.assignee_id and not a.team_id, Code.INVALID_ARGUMENT)
assign_closed = Rule[Assignment, Desk]("ticket {ticket_id} is closed", _status_is(CLOSED), Code.FAILED_PRECONDITION)
assign_cancelled = Rule[Assignment, Desk]("ticket {ticket_id} is cancelled", _status_is(CANCELLED), Code.FAILED_PRECONDITION,
                                          why="A finished ticket is nobody's work any more.")
assignee_unknown = Rule[Assignment, Desk]("user {assignee_id} not found",
                                          lambda a, s, by: bool(a.assignee_id) and person(a.assignee_id or "") is None, Code.NOT_FOUND)
assignee_not_agent = Rule[Assignment, Desk]("{assignee_id} is not an agent",
                                            lambda a, s, by: bool(a.assignee_id) and (p := person(a.assignee_id or "")) is not None and not p.staff,
                                            Code.INVALID_ARGUMENT,
                                            why="A ticket is worked by the desk; a customer cannot be handed one.")

status_required = Rule[Move, Desk]("status is required",
                                   lambda a, s, by: (a.to_status or STATUS_UNSPECIFIED) not in STATUSES, Code.INVALID_ARGUMENT)


def _refused_move(frm: str, to: str):
    return lambda a, s, by: (t := found(a, s)) is not None and t.status == frm and a.to_status == to


MOVES_REFUSED = tuple(
    Rule[Move, Desk](f"cannot move ticket {{ticket_id}} from {word(frm)} to {word(to)}", _refused_move(frm, to), Code.FAILED_PRECONDITION,
                     why="An agent moves a ticket forward along the desk's path; cancelling and reopening have calls of their own.")
    for frm in STATUSES for to in STATUSES if to not in FORWARD.get(frm, ())
)

only_the_customer_reopens = Rule[Any, Desk]("only the customer reopens a ticket",
                                            lambda a, s, by: (t := found(a, s)) is not None and sub(by) != t.customer_id, Code.PERMISSION_DENIED,
                                            why="Reopening says the fix did not hold, which only the person who asked can say.")
cannot_reopen = Rule[Any, Desk]("ticket {ticket_id} cannot be reopened",
                                lambda a, s, by: (t := found(a, s)) is not None and t.status != RESOLVED, Code.FAILED_PRECONDITION,
                                why="Only a resolved ticket comes back, within the reopen window of seven days from its resolution; a closed one stays closed and the customer opens a new one.")

already_closed = Rule[Cancellation, Desk]("ticket {ticket_id} is already closed", _status_is(CLOSED), Code.FAILED_PRECONDITION)
already_cancelled = Rule[Cancellation, Desk]("ticket {ticket_id} is already cancelled", _status_is(CANCELLED), Code.FAILED_PRECONDITION)

cannot_comment = Rule[Note, Desk]("you cannot comment on ticket {ticket_id}",
                                  lambda a, s, by: (t := found(a, s)) is not None and not staff(by) and not is_party(by, t),
                                  Code.PERMISSION_DENIED,
                                  why="A watcher follows the ticket; only the customer, the assignee and the desk speak on it.")
comment_required = Rule[Note, Desk]("comment text is required", lambda a, s, by: not (a.body or "").strip(), Code.INVALID_ARGUMENT)
comment_too_long = Rule[Note, Desk](f"comment is longer than {COMMENT_MAX} characters",
                                    lambda a, s, by: len((a.body or "").strip().encode()) > COMMENT_MAX, Code.INVALID_ARGUMENT)
internal_by_customer = Rule[Note, Desk]("only agents write internal comments", lambda a, s, by: bool(a.internal) and not staff(by),
                                        Code.PERMISSION_DENIED)
comment_closed = Rule[Note, Desk]("ticket {ticket_id} is closed", _status_is(CLOSED), Code.FAILED_PRECONDITION,
                                  why="A closed ticket is finished; a customer with more to say opens a new one.")
comment_cancelled = Rule[Note, Desk]("ticket {ticket_id} is cancelled", _status_is(CANCELLED), Code.FAILED_PRECONDITION)

bad_page_token = Rule[Any, Desk]("invalid page token", lambda a, s, by: offset_of(getattr(a, "page_token", None)) is None, Code.INVALID_ARGUMENT)

query_required = Rule[Search, Desk]("query is required", lambda a, s, by: not a.query, Code.INVALID_ARGUMENT)


def watcher_of(a: Watch, by: Any) -> str:
    """The person a watcher call is about: the one named, or the caller when nobody is."""
    return a.user_id or sub(by)


cannot_manage_watchers = Rule[Watch, Desk]("you cannot change watchers on ticket {ticket_id}",
                                           lambda a, s, by: not staff(by) and watcher_of(a, by) != sub(by), Code.PERMISSION_DENIED,
                                           why="A reader adds or removes only herself; the desk manages everyone else.")
watcher_unknown = Rule[Watch, Desk]("user {user_id} not found",
                                    lambda a, s, by: person(watcher_of(a, by)) is None, Code.NOT_FOUND)

asset_unknown = Rule[AssetLink, Desk]("asset {asset_id} not found", lambda a, s, by: (a.asset_id or "") not in KNOWN_ASSETS, Code.NOT_FOUND)
article_required = Rule[ArticleLink, Desk]("article id is required", lambda a, s, by: not a.article_id, Code.INVALID_ARGUMENT)

services_only = Rule[Any, Desk]("only services sync SLA state", lambda a, s, by: not (isinstance(by, Account) and by.role == "system"),
                                Code.PERMISSION_DENIED,
                                why="The SLA service owns the clock; a person who could write it could stop their own breach.")
