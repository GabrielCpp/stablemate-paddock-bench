"""What the asset service refuses, each with the service's own words."""

from __future__ import annotations

from typing import Any

from ostler.book import Code, Rule

from .cast import PEOPLE
from .paging import offset_of
from .records import ASSIGNED, IN_REPAIR, IN_STOCK, KINDS, RETIRED

LONGEST_TEXT = 500


def _staff(by: Any) -> bool:
    return bool(getattr(by, "staff", False))


def _asset(a: Any, s: Any):
    return s.asset(getattr(a, "asset_id", None))


def _in(status: str):
    return lambda a, s, by: _asset(a, s) is not None and _asset(a, s).status == status


def _known_person(sub: str) -> bool:
    folded = sub.lower()
    if "@" in folded:
        return folded in {f"{p}@example.com" for p in PEOPLE}
    return sub in PEOPLE or folded in PEOPLE


not_signed_in = Rule[Any, Any]("missing credentials", lambda a, s, by: by is None, Code.UNAUTHENTICATED,
                               why="Every call names who makes it. A call with no bearer token is turned away before the service reads it.")

staff_only = Rule[Any, Any]("this action is for agents", lambda a, s, by: not _staff(by), Code.PERMISSION_DENIED,
                            why="The inventory is the IT team's: only an agent or an admin adds, changes, lists or searches assets.")

tag_required = Rule[Any, Any]("tag is required", lambda a, s, by: not (a.tag or "").strip(), Code.INVALID_ARGUMENT,
                              why="The tag is the label on the sticker that every ticket and every search names the asset by.")

kind_required = Rule[Any, Any]("kind is required", lambda a, s, by: a.kind not in KINDS, Code.INVALID_ARGUMENT)

text_too_long = Rule[Any, Any](
    f"text is longer than {LONGEST_TEXT} characters",
    lambda a, s, by: any(len((value or "").encode()) > LONGEST_TEXT for value in (a.model, a.notes, a.location)),
    Code.INVALID_ARGUMENT,
    why="A new asset's model, notes and location each hold at most 500 bytes.")

tag_taken = Rule[Any, Any](
    "an asset with tag {tag} already exists",
    lambda a, s, by: any(r.tag.upper() == (a.tag or "").strip().upper() for r in s.assets),
    Code.FAILED_PRECONDITION,
    why="Two stickers never carry one tag: the service locks a tag in capitals, so 'lt-7' and 'LT-7' are one tag.")

asset_not_found = Rule[Any, Any]("asset {asset_id} not found", lambda a, s, by: _asset(a, s) is None, Code.NOT_FOUND)

cannot_read = Rule[Any, Any](
    "you cannot read asset {asset_id}",
    lambda a, s, by: not _staff(by) and _asset(a, s).holder_id != getattr(by, "handle", None),
    Code.PERMISSION_DENIED,
    why="A customer sees the equipment they hold and nothing else; staff see every asset.")

edit_retired = Rule[Any, Any]("asset {asset_id} is retired", _in(RETIRED), Code.FAILED_PRECONDITION,
                              why="A retired asset's record is final: its model, serial, place and notes no longer change.")

already_retired = Rule[Any, Any]("asset {asset_id} is already retired", _in(RETIRED), Code.FAILED_PRECONDITION)

holder_required = Rule[Any, Any]("holder_id is required", lambda a, s, by: not a.holder_id, Code.INVALID_ARGUMENT,
                                 why="The service checks the holder before it looks at the caller or the asset.")

holder_unknown = Rule[Any, Any]("user {holder_id} not found", lambda a, s, by: not _known_person(a.holder_id),
                                Code.NOT_FOUND,
                                why="An asset goes only to a person the user service knows. The refusal is the user service's own, passed on.")

is_in_stock = Rule[Any, Any]("asset {asset_id} is in_stock", _in(IN_STOCK), Code.FAILED_PRECONDITION)
is_assigned = Rule[Any, Any]("asset {asset_id} is assigned", _in(ASSIGNED), Code.FAILED_PRECONDITION)
is_in_repair = Rule[Any, Any]("asset {asset_id} is in_repair", _in(IN_REPAIR), Code.FAILED_PRECONDITION)
is_retired = Rule[Any, Any]("asset {asset_id} is retired", _in(RETIRED), Code.FAILED_PRECONDITION)

bad_page_token = Rule[Any, Any]("invalid page token", lambda a, s, by: offset_of(a.page_token) is None,
                                Code.INVALID_ARGUMENT,
                                why="A page token is one the service issued: an offset into the list it pages.")
