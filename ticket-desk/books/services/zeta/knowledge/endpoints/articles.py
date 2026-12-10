"""The calls of `knowledge.v1.KnowledgeService`, one Rpc each. Each class is the whole contract of one call. The
server hands every call to the service through the same interceptors: a call with no token is turned away, an error
of the service becomes its gRPC code with the service's message."""

from ostler.book import STATUS, Answer, Bearer, Code, Rpc

from ..model import actions
from .shapes import ARTICLE, ARTICLE_PAGE, BY_ID, CREATE, LISTING, RATE, SEARCH, SUGGEST, SUGGESTIONS, TICKETS, TICKETS_OF, UPDATE

SERVER = "knowledge/server/server.go::"
SERVED = (SERVER + "New", SERVER + "Server.Register", SERVER + "toProto", "knowledge/app/commands.go::NewRootCmd",
          "knowledge/app/container.go::NewContainer", "knowledge/app/container.go::Container.ServeRunner")
SERVICE = "knowledge/service/service.go::"
STORE = "knowledge/store/store.go::"

AUTH = (Bearer(),)
NOT_SIGNED_IN = Answer(Code.UNAUTHENTICATED, STATUS, "no token, or one the identity provider did not sign")
UNAVAILABLE = Answer(Code.UNAVAILABLE, STATUS, "the user service or the identity provider did not answer")
STAFF_ONLY = Answer(Code.PERMISSION_DENIED, STATUS, "the caller is a customer: only agents and admins manage articles")
NO_ARTICLE = Answer(Code.NOT_FOUND, STATUS, "no article has this id")
INVALID = Answer(Code.INVALID_ARGUMENT, STATUS, "a field rule is broken: the first one, in the order title, body, category, tags")
BAD_TOKEN = Answer(Code.INVALID_ARGUMENT, STATUS, "the page token is not one the service issued")
KNOWLEDGE = "knowledge.v1.KnowledgeService/"


class CreateArticle(Rpc):
    rpc = KNOWLEDGE + "CreateArticle"
    host = "knowledge"
    auth = AUTH
    body = CREATE
    answers = (
        Answer(Code.OK, ARTICLE, "the new draft, with the id the service counted up and the caller as its author", creates="id"),
        INVALID,
        STAFF_ONLY,
        NOT_SIGNED_IN,
        UNAVAILABLE,
    )
    source = (SERVER + "Server.CreateArticle", SERVER + "result", SERVICE + "Service.Create", SERVICE + "Service.staff",
              SERVICE + "validate", SERVICE + "normalizeTags", STORE + "Store.NextID", STORE + "Store.Create", *SERVED)
    does = "Drafts an article. Customers cannot see it until an agent publishes it."
    carries = actions.CreateArticle


class UpdateArticle(Rpc):
    rpc = KNOWLEDGE + "UpdateArticle"
    host = "knowledge"
    auth = AUTH
    body = UPDATE
    answers = (
        Answer(Code.OK, ARTICLE, "the article after the change; a published article stays published"),
        INVALID,
        Answer(Code.FAILED_PRECONDITION, STATUS, "the article is archived"),
        NO_ARTICLE,
        STAFF_ONLY,
        NOT_SIGNED_IN,
        UNAVAILABLE,
    )
    source = (SERVER + "Server.UpdateArticle", SERVER + "result", SERVICE + "Service.Update", SERVICE + "Service.save",
              SERVICE + "Service.staff", SERVICE + "validate", SERVICE + "normalizeTags", STORE + "Store.Get",
              STORE + "Store.Save", *SERVED)
    does = ("Changes an article's title, body, category or tags. A field left out keeps its value, so tags cannot be "
            "emptied by sending none. Any agent may edit any article; the author stays who drafted it.")
    carries = actions.EditArticle


class PublishArticle(Rpc):
    rpc = KNOWLEDGE + "PublishArticle"
    host = "knowledge"
    auth = AUTH
    body = BY_ID
    answers = (
        Answer(Code.OK, ARTICLE, "the article, now published"),
        Answer(Code.FAILED_PRECONDITION, STATUS, "the article is already published"),
        NO_ARTICLE,
        STAFF_ONLY,
        NOT_SIGNED_IN,
        UNAVAILABLE,
    )
    source = (SERVER + "Server.PublishArticle", SERVER + "result", SERVICE + "Service.Publish", SERVICE + "Service.save",
              SERVICE + "Service.staff", STORE + "Store.Get", STORE + "Store.Save", *SERVED)
    does = "Publishes a draft for customers, or brings an archived article back."
    carries = actions.PublishArticle


class ArchiveArticle(Rpc):
    rpc = KNOWLEDGE + "ArchiveArticle"
    host = "knowledge"
    auth = AUTH
    body = BY_ID
    answers = (
        Answer(Code.OK, ARTICLE, "the article, now archived"),
        Answer(Code.FAILED_PRECONDITION, STATUS, "the article is already archived"),
        NO_ARTICLE,
        STAFF_ONLY,
        NOT_SIGNED_IN,
        UNAVAILABLE,
    )
    source = (SERVER + "Server.ArchiveArticle", SERVER + "result", SERVICE + "Service.Archive", SERVICE + "Service.save",
              SERVICE + "Service.staff", STORE + "Store.Get", STORE + "Store.Save", *SERVED)
    does = "Retires an article, published or still a draft. Customers no longer see it, and it can no longer be edited."
    carries = actions.ArchiveArticle


class GetArticle(Rpc):
    rpc = KNOWLEDGE + "GetArticle"
    host = "knowledge"
    auth = AUTH
    body = BY_ID
    answers = (
        Answer(Code.OK, ARTICLE, "the article"),
        Answer(Code.NOT_FOUND, STATUS, "no article has this id, or the caller is a customer and it is not published"),
        NOT_SIGNED_IN,
        UNAVAILABLE,
    )
    source = (SERVER + "Server.GetArticle", SERVER + "result", SERVICE + "Service.Get", SERVICE + "Service.visible",
              STORE + "Store.Get", *SERVED)
    does = "Reads one article. Staff read every article; a customer reads a published one only."
    carries = actions.ReadArticle


class ListArticles(Rpc):
    rpc = KNOWLEDGE + "ListArticles"
    host = "knowledge"
    auth = AUTH
    body = LISTING
    answers = (
        Answer(Code.OK, ARTICLE_PAGE, "one page of the articles the caller may read that match every filter, the most recently saved first"),
        BAD_TOKEN,
        NOT_SIGNED_IN,
        UNAVAILABLE,
    )
    source = (SERVER + "Server.ListArticles", SERVER + "statusFromProto", SERVER + "pageToProto", SERVICE + "Service.List",
              SERVICE + "Service.visible", SERVICE + "paged", STORE + "Store.All", *SERVED)
    does = ("Lists articles a page at a time. Staff list every status; a customer lists published articles only. "
            "A rating or a ticket link does not move an article in the list; an edit, a publication or an archiving does.")
    carries = actions.ListArticles


class SearchArticles(Rpc):
    rpc = KNOWLEDGE + "SearchArticles"
    host = "knowledge"
    auth = AUTH
    body = SEARCH
    answers = (
        Answer(Code.OK, ARTICLE_PAGE, "one page of the matches the caller may read, best match first, then by id"),
        BAD_TOKEN,
        NOT_SIGNED_IN,
        UNAVAILABLE,
    )
    source = (SERVER + "Server.SearchArticles", SERVER + "pageToProto", SERVICE + "Service.Search", SERVICE + "Service.visible",
              SERVICE + "paged", STORE + "Store.All", *SERVED)
    does = ("Searches the articles the caller may read. Each word of three letters or more that is not a common word "
            "scores four in a title, three in the tags and one in the body; an article that scores nothing is left out.")
    carries = actions.SearchArticles


class SuggestArticles(Rpc):
    rpc = KNOWLEDGE + "SuggestArticles"
    host = "knowledge"
    auth = AUTH
    body = SUGGEST
    answers = (
        Answer(Code.OK, SUGGESTIONS, "the three published articles that fit the ticket best"),
        NOT_SIGNED_IN,
        UNAVAILABLE,
    )
    source = (SERVER + "Server.SuggestArticles", SERVICE + "Service.Suggest", STORE + "Store.All", *SERVED)
    does = ("Suggests published articles for a ticket being written: the words of its title weigh most, then an article "
            "of the ticket's category, then up to four more helpful than unhelpful votes. Customers and staff get the same.")
    carries = actions.SuggestArticles


class RateArticle(Rpc):
    rpc = KNOWLEDGE + "RateArticle"
    host = "knowledge"
    auth = AUTH
    body = RATE
    answers = (
        Answer(Code.OK, ARTICLE, "the article with the vote counted"),
        Answer(Code.FAILED_PRECONDITION, STATUS, "the caller has already rated this article"),
        Answer(Code.NOT_FOUND, STATUS, "no article has this id, or it is not published"),
        NOT_SIGNED_IN,
        UNAVAILABLE,
    )
    source = (SERVER + "Server.RateArticle", SERVER + "result", SERVICE + "Service.Rate", STORE + "Store.Get",
              STORE + "Store.Rate", STORE + "Store.add", *SERVED)
    does = "Counts one person's verdict on a published article, helpful or not. Each person rates an article once."
    carries = actions.RateArticle


class ListArticleTickets(Rpc):
    rpc = KNOWLEDGE + "ListArticleTickets"
    host = "knowledge"
    auth = AUTH
    body = TICKETS_OF
    answers = (
        Answer(Code.OK, TICKETS, "the ids of the tickets that cite the article now"),
        NO_ARTICLE,
        STAFF_ONLY,
        NOT_SIGNED_IN,
        UNAVAILABLE,
    )
    source = (SERVER + "Server.ListArticleTickets", SERVICE + "Service.Tickets", SERVICE + "Service.staff",
              STORE + "Store.Get", STORE + "Store.Tickets", *SERVED)
    does = "Lists the tickets that cite an article, for staff. A ticket cites an article when an agent attaches it to the ticket."
    carries = actions.ListTickets


ALL = (CreateArticle, UpdateArticle, PublishArticle, ArchiveArticle, GetArticle, ListArticles, SearchArticles,
       SuggestArticles, RateArticle, ListArticleTickets)
