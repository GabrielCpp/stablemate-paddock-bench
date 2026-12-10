"""Why the knowledge service says no. Each message is the one the service sends, word for word, with the gRPC code
it maps to. A rule reads the request (`a`), the state (`s`) and the caller (`by`)."""

from __future__ import annotations

from typing import Any

from ostler.book import Code, Rule

from ..fixtures import Article, Edit, Vote
from ..fixtures.article import BODY_MAX, TAGS_MAX, TITLE_MAX
from .cast import is_staff
from .paging import offset_of
from .records import ARCHIVED, CATEGORIES, PUBLISHED
from .state import Knowledge


def normalized(tags: tuple[str, ...] | None) -> tuple[str, ...]:
    """Tags as the service keeps them: trimmed, lower case, blanks dropped, each once, in the order sent."""
    out: list[str] = []
    for tag in tags or ():
        t = tag.strip().lower()
        if t and t not in out:
            out.append(t)
    return tuple(out)


def bad_title(title: str | None) -> bool:
    t = (title or "").strip()
    return not t or len(t.encode()) > TITLE_MAX


def bad_body(body: str | None) -> bool:
    return not (body or "").strip() or len((body or "").encode()) > BODY_MAX


def _missing(a: Any, s: Knowledge) -> bool:
    return (a.article_id or "") not in s.articles


def _status(a: Any, s: Knowledge) -> str | None:
    return None if _missing(a, s) else s.articles[a.article_id].status


def edited_title(a: Edit, s: Knowledge) -> str:
    return a.title.strip() if a.title else s.articles[a.article_id].title


def edited_body(a: Edit, s: Knowledge) -> str:
    return a.body if a.body else s.articles[a.article_id].body


def edited_category(a: Edit, s: Knowledge) -> str:
    return a.category if a.category else s.articles[a.article_id].category


not_staff = Rule[Any, Knowledge]("only agents can manage articles", lambda a, s, by: not is_staff(by), Code.PERMISSION_DENIED,
                                 why="Articles are the help desk's own answers: agents and admins write, publish and archive them, and see which tickets cite them.")

title_invalid = Rule[Article, Knowledge](f"title is required and at most {TITLE_MAX} characters",
                                         lambda a, s, by: bad_title(a.title), Code.INVALID_ARGUMENT)
body_invalid = Rule[Article, Knowledge](f"body is required and at most {BODY_MAX} characters",
                                        lambda a, s, by: bad_body(a.body), Code.INVALID_ARGUMENT)
unknown_category = Rule[Article, Knowledge]('unknown category "{category}"',
                                            lambda a, s, by: (a.category or "") not in CATEGORIES, Code.INVALID_ARGUMENT,
                                            why="An article files under one of the five ticket categories, so a suggestion can favour the category of the ticket being written.")
too_many_tags = Rule[Article, Knowledge](f"an article takes at most {TAGS_MAX} tags",
                                         lambda a, s, by: len(normalized(a.tags)) > TAGS_MAX, Code.INVALID_ARGUMENT)

not_found = Rule[Any, Knowledge]("article {article_id} not found", lambda a, s, by: _missing(a, s), Code.NOT_FOUND)
hidden = Rule[Any, Knowledge]("article {article_id} not found",
                              lambda a, s, by: not is_staff(by) and _status(a, s) != PUBLISHED, Code.NOT_FOUND,
                              why="A customer reads published articles only. A draft is unfinished and an archived article no longer holds, so for a customer neither exists.")
not_rateable = Rule[Vote, Knowledge]("article {article_id} not found", lambda a, s, by: _status(a, s) != PUBLISHED, Code.NOT_FOUND,
                                     why="Only a published article takes votes, from staff as from customers: a vote is a reader's verdict on what customers can read.")
already_rated = Rule[Vote, Knowledge]("you already rated this article",
                                      lambda a, s, by: by is not None and f"{a.article_id}#{by.identity}" in s.ratings,
                                      Code.FAILED_PRECONDITION,
                                      why="Each person counts once per article, so the helpful and unhelpful counts are people, not clicks.")

archived_frozen = Rule[Edit, Knowledge]("archived articles cannot be edited", lambda a, s, by: _status(a, s) == ARCHIVED,
                                        Code.FAILED_PRECONDITION,
                                        why="An archived article is kept as it was retired. To change it, an agent publishes it again first.")
edit_too_many_tags = Rule[Edit, Knowledge](f"an article takes at most {TAGS_MAX} tags",
                                           lambda a, s, by: bool(a.tags) and len(normalized(a.tags)) > TAGS_MAX, Code.INVALID_ARGUMENT)
edit_title_invalid = Rule[Edit, Knowledge](f"title is required and at most {TITLE_MAX} characters",
                                           lambda a, s, by: not _missing(a, s) and bad_title(edited_title(a, s)), Code.INVALID_ARGUMENT)
edit_body_invalid = Rule[Edit, Knowledge](f"body is required and at most {BODY_MAX} characters",
                                          lambda a, s, by: not _missing(a, s) and bad_body(edited_body(a, s)), Code.INVALID_ARGUMENT)
edit_unknown_category = Rule[Edit, Knowledge]('unknown category "{category}"',
                                              lambda a, s, by: not _missing(a, s) and edited_category(a, s) not in CATEGORIES,
                                              Code.INVALID_ARGUMENT)

already_published = Rule[Article, Knowledge]("article {article_id} is already published",
                                             lambda a, s, by: _status(a, s) == PUBLISHED, Code.FAILED_PRECONDITION)
already_archived = Rule[Article, Knowledge]("article {article_id} is already archived",
                                            lambda a, s, by: _status(a, s) == ARCHIVED, Code.FAILED_PRECONDITION)

invalid_page_token = Rule[Any, Knowledge]("invalid page token", lambda a, s, by: offset_of(a.page_token) is None,
                                          Code.INVALID_ARGUMENT)

CREATE_RULES = (not_staff, title_invalid, body_invalid, unknown_category, too_many_tags)
EDIT_RULES = (not_staff, not_found, archived_frozen, edit_too_many_tags, edit_title_invalid, edit_body_invalid, edit_unknown_category)
