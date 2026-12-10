"""What the knowledge service does. Each action says what it accepts, the rules it checks in the order the service
checks them, and what it reduces to: a transaction for a write, a selection or a value shown for a read."""

from __future__ import annotations

from typing import Any
from uuid import uuid4

from ostler.book import Action, Actor, Create, Delete, Select, Show, Transaction, Update

from ..fixtures import Article, Citation, Edit, Listing, Query, Suggestion, Vote
from . import rules
from .cast import is_staff
from .paging import page
from .records import ARCHIVED, DRAFT, PUBLISHED, UNSPECIFIED, ArticlePage, ArticleRecord, RatingRecord, Suggestions, \
    TicketLinkRecord, TicketList
from .state import Knowledge

SERVICE = "knowledge/service/service.go::"
DOMAIN = "knowledge/domain/article.go::"
STORE = "knowledge/store/store.go::"
LINKS = "knowledge/handlers/links.go::"

SUGGESTED = 3


def _tick(s: Knowledge) -> int:
    return 1 + max((r.touched for r in s.articles), default=0)


def _made(s: Knowledge) -> int:
    return 1 + max((r.made for r in s.articles), default=0)


def saved(s: Knowledge, record: ArticleRecord, **changes: Any) -> ArticleRecord:
    """The article after a save, which moves it to the top of the newest-first list."""
    return ArticleRecord(**{**vars(record), **changes, "touched": _tick(s)})


def visible(record: ArticleRecord, by: Actor | None) -> bool:
    return is_staff(by) or record.status == PUBLISHED


def newest_first(record: ArticleRecord) -> int:
    return -record.touched


def topic_of(text: str | None) -> str:
    """The one word a question names. The book asks only with topics, two-letter words the run mints, so the service
    reads the minted part alone: a word under three letters is no search word, and the minted suffix is."""
    return (text or "").strip().lower()


class CreateArticle(Action[Article, Knowledge]):
    """An agent drafts an article."""

    accept = Article
    rules = rules.CREATE_RULES
    source = (SERVICE + "Service.Create", SERVICE + "Service.staff", SERVICE + "validate", SERVICE + "normalizeTags")

    @staticmethod
    def reduce(a: Article, s: Knowledge, by: Actor | None) -> Transaction:
        a.set(id=str(uuid4()))
        assert a.id is not None and by is not None
        return Transaction(Create(s.articles, ArticleRecord(
            a.id, (a.title or "").strip(), a.body or "", a.category or "", rules.normalized(a.tags), DRAFT, by.identity,
            made=_made(s), touched=_tick(s))))


class EditArticle(Action[Edit, Knowledge]):
    """An agent changes what an article says. A field left out keeps its value."""

    accept = Edit
    rules = rules.EDIT_RULES
    source = (SERVICE + "Service.Update", SERVICE + "Service.save", SERVICE + "Service.staff", SERVICE + "validate",
              SERVICE + "normalizeTags")

    @staticmethod
    def reduce(a: Edit, s: Knowledge, by: Actor | None) -> Transaction:
        record = s.articles[a.article_id]
        tags = rules.normalized(a.tags) if a.tags else record.tags
        return Transaction(Update(s.articles, record.id, saved(
            s, record, title=rules.edited_title(a, s), body=rules.edited_body(a, s), category=rules.edited_category(a, s),
            tags=tags)))


class MoveArticle(Action[Article, Knowledge]):
    """An agent moves an article to the status `to` names."""

    accept = Article
    to: str = ""

    @classmethod
    def reduce(cls, a: Article, s: Knowledge, by: Actor | None) -> Transaction:
        record = s.articles[a.article_id]
        return Transaction(Update(s.articles, record.id, saved(s, record, status=cls.to)))


class PublishArticle(MoveArticle):
    """An agent publishes a draft, or brings an archived article back."""

    to = PUBLISHED
    rules = (rules.not_staff, rules.not_found, rules.already_published)
    source = (SERVICE + "Service.Publish", SERVICE + "Service.save", SERVICE + "Service.staff")


class ArchiveArticle(MoveArticle):
    """An agent retires an article, published or still a draft."""

    to = ARCHIVED
    rules = (rules.not_staff, rules.not_found, rules.already_archived)
    source = (SERVICE + "Service.Archive", SERVICE + "Service.save", SERVICE + "Service.staff")


class ReadArticle(Action[Article, Knowledge]):
    """Someone opens one article."""

    accept = Article
    rules = (rules.not_found, rules.hidden)
    source = (SERVICE + "Service.Get", SERVICE + "Service.visible")

    @staticmethod
    def reduce(a: Article, s: Knowledge, by: Actor | None) -> Select[ArticleRecord]:
        return Select(s.articles, where=lambda r: r.id == a.article_id)


class ListArticles(Action[Listing, Knowledge]):
    """Someone lists the articles they may read, newest change first, filtered by category, status and tag."""

    accept = Listing
    rules = (rules.invalid_page_token,)
    source = (SERVICE + "Service.List", SERVICE + "Service.visible", SERVICE + "paged", DOMAIN + "Article.HasTag")

    @staticmethod
    def reduce(a: Listing, s: Knowledge, by: Actor | None) -> Show:
        def keep(r: ArticleRecord) -> bool:
            return (visible(r, by) and (not a.category or r.category == a.category)
                    and (a.status in (None, "", UNSPECIFIED) or r.status == a.status)
                    and (not a.tag or r.carries(a.tag)))

        rows = sorted((r for r in s.articles if keep(r)), key=newest_first)
        articles, token = page(rows, a.page_size, a.page_token)
        return Show(ArticlePage(articles, token))


def search_score(record: ArticleRecord, topic: str) -> int:
    """What a search word earns an article: four in the title, three in the tags, one in the body. A topic lives in
    the tags only."""
    return 3 if topic and record.carries(topic) else 0


class SearchArticles(Action[Query, Knowledge]):
    """Someone searches the articles they may read for a word."""

    accept = Query
    rules = (rules.invalid_page_token,)
    source = (SERVICE + "Service.Search", SERVICE + "Service.visible", SERVICE + "paged", DOMAIN + "Search",
              DOMAIN + "Tokens", DOMAIN + "Article.Score")

    @staticmethod
    def reduce(a: Query, s: Knowledge, by: Actor | None) -> Show:
        topic = topic_of(a.query)
        hits = [r for r in s.articles if visible(r, by) and search_score(r, topic) > 0]
        hits.sort(key=lambda r: (-search_score(r, topic), r.made))
        articles, token = page(hits, a.page_size, a.page_token)
        return Show(ArticlePage(articles, token))


def suggestion_score(record: ArticleRecord, topic: str, category: str | None) -> int:
    score = search_score(record, topic) * 10
    if category and record.category == category:
        score += 5
    return score + min(record.helpful - record.unhelpful, 4)


class SuggestArticles(Action[Suggestion, Knowledge]):
    """The desk suggests the three published articles that best fit a ticket being written."""

    accept = Suggestion
    source = (SERVICE + "Service.Suggest", DOMAIN + "Suggest", DOMAIN + "Tokens", DOMAIN + "Article.Score")

    @staticmethod
    def reduce(a: Suggestion, s: Knowledge, by: Actor | None) -> Show:
        topic = topic_of(a.title)
        fits = [r for r in s.articles if r.status == PUBLISHED and search_score(r, topic) > 0]
        fits.sort(key=lambda r: (-suggestion_score(r, topic, a.category), r.made))
        return Show(Suggestions(tuple(fits[:SUGGESTED])))


class RateArticle(Action[Vote, Knowledge]):
    """A reader says whether a published article helped."""

    accept = Vote
    rules = (rules.not_found, rules.not_rateable, rules.already_rated)
    source = (SERVICE + "Service.Rate",)

    @staticmethod
    def reduce(a: Vote, s: Knowledge, by: Actor | None) -> Transaction:
        assert by is not None
        record = s.articles[a.article_id]
        counted = (ArticleRecord(**{**vars(record), "helpful": record.helpful + 1}) if a.helpful
                   else ArticleRecord(**{**vars(record), "unhelpful": record.unhelpful + 1}))
        return Transaction(Create(s.ratings, RatingRecord(f"{record.id}#{by.identity}", record.id, by.identity, a.helpful)),
                           Update(s.articles, record.id, counted))


class ListTickets(Action[Article, Knowledge]):
    """An agent sees which tickets cite an article."""

    accept = Article
    rules = (rules.not_staff, rules.not_found)
    source = (SERVICE + "Service.Tickets", SERVICE + "Service.staff")

    @staticmethod
    def reduce(a: Article, s: Knowledge, by: Actor | None) -> Show:
        return Show(TicketList(tuple(sorted(link.ticket_id for link in s.links if link.article_id == a.article_id))))


def _link_key(article_id: str, ticket_id: str) -> str:
    return f"{article_id}#{ticket_id}"


class HearTicketChanged(Action[Citation, Knowledge]):
    """The service hears that a ticket was opened or its articles changed, and keeps its links in step: every article
    the ticket cites now is linked once, and an article it no longer cites is unlinked."""

    accept = Citation
    source = (LINKS + "Links.Handle", LINKS + "split", STORE + "Store.Link", STORE + "Store.Unlink")

    @staticmethod
    def reduce(a: Citation, s: Knowledge, by: Actor | None) -> Transaction:
        ticket = a.ticket_id or ""
        counts = {r.id: r.linked_tickets for r in s.articles}
        changes: list[Any] = []
        now = [c.id for c in a.cites if c.id in s.articles]
        for article_id in now:
            if _link_key(article_id, ticket) not in s.links:
                changes.append(Create(s.links, TicketLinkRecord(_link_key(article_id, ticket), article_id, ticket)))
                counts[article_id] += 1
        for before in a.cited_before:
            if before.id in now or _link_key(before.id or "", ticket) not in s.links:
                continue
            changes.append(Delete(s.links, _link_key(before.id or "", ticket)))
            counts[before.id or ""] -= 1
        for article_id, count in counts.items():
            if count != s.articles[article_id].linked_tickets:
                changes.append(Update(s.articles, article_id,
                                      ArticleRecord(**{**vars(s.articles[article_id]), "linked_tickets": count})))
        return Transaction(*changes)
