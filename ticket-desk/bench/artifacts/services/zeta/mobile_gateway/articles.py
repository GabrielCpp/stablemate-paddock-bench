from __future__ import annotations

from typing import assert_never

from ostler.servicebook import Answer, Endpoint, Field, From, Listed, Nothing, Opaque
from services.third_party.company_sign_in.actors import customer
from services.zeta.mobile_gateway.answers import ForgedToken, NoCredentials, NotFound, NotNow
from services.zeta.mobile_gateway.finding import FindArticle, Gone, RatedBefore, There
from services.zeta.mobile_gateway.home import article
from services.zeta.mobile_gateway.model.shelf import Article
from services.zeta.shared.caller import BadToken, CheckCaller, NoToken, SignedIn

page = {
    "id": Article.id, "title": Article.title, "body": Field(str), "category": Field(str), "tags": Listed(Field(str)),
    "helpful": Field(int), "unhelpful": Field(int), "updatedAt": Opaque(why="the service reads its own clock"),
}


class ArticlesFound(Answer, code=200):
    articles: list[dict]
    nextPageToken: str


class SearchArticles(Endpoint):
    """Finds the help articles that hold the words a person searches for."""

    route = "GET /v1/articles"
    by = customer
    headers = {"Authorization": CheckCaller.token}
    takes = {"query": Field(str, required=False), "page_size": Field(int, required=False),
             "page_token": Field(str, required=False)}
    caller: CheckCaller.Outcome = From(CheckCaller)
    source = "mobile-gateway/service/more.go::SearchKnowledge"

    def result(self) -> ArticlesFound | NoCredentials | ForgedToken:
        match self.caller:
            case NoToken():
                return NoCredentials()
            case BadToken():
                return ForgedToken()
            case SignedIn():
                pass
            case _:
                assert_never(self.caller)
        return ArticlesFound(articles=Listed(article), nextPageToken=Field(str))


class ArticleRead(Answer, code=200, shape=page):
    pass


class ReadArticle(Endpoint):
    """Gives one help article whole."""

    route = "GET /v1/articles/{article_id}"
    by = customer
    headers = {"Authorization": CheckCaller.token}
    takes = {"article_id": Article.id}
    caller: CheckCaller.Outcome = From(CheckCaller)
    named: FindArticle.Outcome = From(FindArticle)
    source = "mobile-gateway/service/more.go::GetArticle"

    def result(self) -> ArticleRead | NotFound | NoCredentials | ForgedToken:
        match self.caller:
            case NoToken():
                return NoCredentials()
            case BadToken():
                return ForgedToken()
            case SignedIn():
                pass
            case _:
                assert_never(self.caller)
        match self.named:
            case Gone():
                return NotFound()
            case There() | RatedBefore():
                return ArticleRead()
            case _:
                assert_never(self.named)


class ArticleRated(Answer, code=200, shape=page):
    pass


class RateArticle(Endpoint):
    """Counts whether an article helped, once for each person."""

    route = "POST /v1/articles/{article_id}:rate"
    by = customer
    headers = {"Authorization": CheckCaller.token}
    takes = {"article_id": Article.id, "helpful": Field(bool)}
    caller: CheckCaller.Outcome = From(CheckCaller)
    named: FindArticle.Outcome = From(FindArticle)
    source = "mobile-gateway/service/more.go::RateArticle"

    def result(self) -> tuple[ArticleRated, Nothing] | NotFound | NotNow | NoCredentials | ForgedToken:
        match self.caller:
            case NoToken():
                return NoCredentials()
            case BadToken():
                return ForgedToken()
            case SignedIn():
                pass
            case _:
                assert_never(self.caller)
        match self.named:
            case Gone():
                return NotFound()
            case RatedBefore():
                return NotNow()
            case There():
                return ArticleRated(), Nothing("the answer carries the new count")
            case _:
                assert_never(self.named)
