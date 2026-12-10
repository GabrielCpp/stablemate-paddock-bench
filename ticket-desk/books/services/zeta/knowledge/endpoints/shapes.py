"""The messages the knowledge service takes and answers, each declared once, under the names the proto gives them."""

from ostler.book import Bool, Enum, Field, Id, Int, List, Object, Str, Token

from ..fixtures.article import BODY_MAX, TITLE_MAX
from ..model.lists import ARTICLES
from ..model.records import STATUSES, Account, ArticleRecord, TicketRef, Topic

ARTICLE_ID = Id(ArticleRecord, Str())
TOPIC = Id(Topic, Str(), minted="a cell finds its own articles by a word no other cell, run or person has put in a tag")
TICKET_ID = Id(TicketRef, Str(), strangers="the ticket service issues ticket ids; the book types the ids its ticket events carry")
PAGE = Token("page")

ARTICLE = Object(
    "Article",
    id=Field(ARTICLE_ID, does="KB- and a number the service counts up"),
    title=Field(Str(max_len=TITLE_MAX), does="as sent, without surrounding spaces"),
    body=Field(Str(max_len=BODY_MAX), does="as sent"),
    category=Field(Str(), does="one of hardware, software, access, network and other"),
    tags=Field(List(TOPIC), does="trimmed, lower case, each once, in the order sent"),
    status=Field(Enum(STATUSES)),
    author_id=Field(Id(Account, Str(), strangers="the identity provider names each account; the author is the sub of the account that drafted the article"),
                    does="the account that drafted the article"),
    helpful=Field(Int(), does="the people who said it helped"),
    unhelpful=Field(Int(), does="the people who said it did not"),
    linked_tickets=Field(Int(), does="the tickets that cite the article now"),
    created_at=Field(Str(format="date-time"), opaque="the service stamps its own clock; the model keeps the order of creation instead"),
    updated_at=Field(Str(format="date-time"), opaque="the service stamps its own clock at each save; the model keeps the order of saves instead"),
)

ARTICLE_PAGE = Object(
    "ListArticlesResponse",
    articles=Field(List(ARTICLE, entries=ARTICLES)),
    next_page_token=Field(PAGE, does="empty on the last page"),
)

SUGGESTIONS = Object("SuggestArticlesResponse", articles=Field(List(ARTICLE, entries=ARTICLES), does="three at most"))

TICKETS = Object("ListArticleTicketsResponse", ticket_ids=Field(List(TICKET_ID), does="in the order of their ids"))

CREATE = Object(
    "CreateArticleRequest",
    title=Field(Str(max_len=TITLE_MAX), does="required; trimmed"),
    body=Field(Str(max_len=BODY_MAX), does="required"),
    category=Field(Str(classes={"unknown category": "printers", "another category": "network"}), does="one of the five ticket categories"),
    tags=Field(List(TOPIC), required=False, does="ten at most once normalized"),
)

UPDATE = Object(
    "UpdateArticleRequest",
    article_id=Field(ARTICLE_ID),
    title=Field(Str(max_len=TITLE_MAX), required=False, does="left out keeps the title"),
    body=Field(Str(max_len=BODY_MAX), required=False, does="left out keeps the body"),
    category=Field(Str(classes={"unknown category": "printers", "another category": "network"}), required=False, does="left out keeps the category"),
    tags=Field(List(TOPIC), required=False, does="left out, or sent empty, keeps the tags"),
)

BY_ID = Object("ArticleIdRequest", article_id=Field(ARTICLE_ID))

LISTING = Object(
    "ListArticlesRequest",
    category=Field(Str(classes={"unknown category": "printers", "another category": "network"}), required=False, does="only this category; left out lists every one"),
    status=Field(Enum(STATUSES), required=False, does="only this status; UNSPECIFIED or left out lists every one"),
    tag=Field(TOPIC, required=False, does="only articles carrying this tag, whatever its case"),
    page_size=Field(Int(), required=False, does="twenty-five when left out, a hundred at most"),
    page_token=Field(PAGE, required=False, does="the token of the page before"),
)

SEARCH = Object(
    "SearchArticlesRequest",
    query=Field(TOPIC, required=False, does="the words to look for; a query with no word of three letters finds nothing"),
    page_size=Field(Int(), required=False, does="twenty-five when left out, a hundred at most"),
    page_token=Field(PAGE, required=False, does="the token of the page before"),
)

SUGGEST = Object(
    "SuggestArticlesRequest",
    title=Field(TOPIC, required=False, does="the title of the ticket being written"),
    category=Field(Str(classes={"unknown category": "printers", "another category": "network"}), required=False, does="the ticket's category, which an article of the same category is favoured for"),
)

RATE = Object("RateArticleRequest", article_id=Field(ARTICLE_ID), helpful=Field(Bool(), required=False, does="left out says it did not help"))

TICKETS_OF = Object("ListArticleTicketsRequest", article_id=Field(ARTICLE_ID))
