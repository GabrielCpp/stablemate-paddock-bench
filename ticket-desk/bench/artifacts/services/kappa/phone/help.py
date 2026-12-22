from __future__ import annotations

from typing import Literal, assert_never

from ostler.servicebook import From, GoesTo, Interaction, Part, Screen, Shows, Unreachable
from services.kappa.phone.home import Home
from services.kappa.phone.sign_in import Welcome
from services.kappa.phone.tabs import NOTICES, Tabs
from services.kappa.shared.actors import customer
from services.zeta.mobile_gateway.answers import ForgedToken, NoCredentials, NotFound, NotNow
from services.zeta.mobile_gateway.articles import ArticleRated, ArticleRead, ArticlesFound, RateArticle, ReadArticle, SearchArticles
from services.zeta.mobile_gateway.model.shelf import Article


class HelpCentre(Screen):
    """Looks for articles that help."""

    by = customer
    frame = Tabs
    read: Literal["shown", "failed"] = From(
        SearchArticles, Unreachable,
        collapse={"shown": (ArticlesFound,), "failed": (NoCredentials, ForgedToken, Unreachable)},
        code="lib/state/help/help_view_model.dart::HelpViewModel")
    title = Part("heading", "Help centre")
    search = Part("textbox", "Search articles")
    nothing = Part("text", "No articles found.")
    failure = Part("text", "Could not load: {reason}")
    retry = Part("button", "Retry")
    source = "lib/features/help/screens/help_screen.dart::HelpScreen"

    def result(self) -> Shows | GoesTo:
        if self.actor != customer:
            return GoesTo(Welcome)
        match self.read:
            case "shown":
                return Shows(self.title, self.search, self.nothing)
            case "failed":
                return Shows(self.title, self.failure, self.retry)
            case _:
                assert_never(self.read)


class HelpFound(Screen):
    """Lists the articles that hold the words searched for."""

    by = customer
    frame = Tabs
    title = Part("heading", "Help centre")
    search = Part("textbox", "Search articles")
    article = Part("button", "{article} {topic}")
    source = "lib/features/help/screens/help_screen.dart::HelpScreen"

    def result(self) -> Shows | GoesTo:
        if self.actor != customer:
            return GoesTo(Welcome)
        return Shows(self.title, self.search, self.article)


class ArticlePage(Screen):
    """Shows one article, and asks whether it helped."""

    by = customer
    frame = None
    reads = (NOTICES,)
    read: Literal["shown", "failed"] = From(
        ReadArticle, Unreachable, sends={"article_id": Article.id},
        collapse={"shown": (ArticleRead,), "failed": (NotFound, NoCredentials, ForgedToken, Unreachable)},
        code="lib/state/help/article_view_model.dart::ArticleViewModel")
    back = Part("button", "Back")
    heading = Part("heading", "Article")
    told = Part("text", "{told}")
    helped = Part("text", "{helpful:number} found this helpful")
    question = Part("text", "Was this article helpful?")
    yes = Part("button", "Yes")
    no = Part("button", "No")
    failure = Part("text", "Could not load: {reason}")
    retry = Part("button", "Retry")
    source = "lib/features/help/screens/article_screen.dart::ArticleScreen"

    def result(self) -> Shows | GoesTo:
        if self.actor != customer:
            return GoesTo(Welcome)
        match self.read:
            case "shown":
                return Shows(self.back, self.heading, self.told, self.helped, self.question, self.yes, self.no, disabled=())
            case "failed":
                return Shows(self.back, self.heading, self.failure, self.retry)
            case _:
                assert_never(self.read)


class OpenHelp(Interaction):
    """Opens the help centre from its tab."""

    on = Home
    touches = (Tabs.help,)
    source = "lib/features/shell/screens/main_shell.dart::MainShell"

    def result(self) -> GoesTo:
        return GoesTo(HelpCentre)


class SearchInVain(Interaction):
    """Searches for words no article holds."""

    on = HelpCentre
    touches = (HelpCentre.search,)
    source = "lib/state/help/help_view_model.dart::HelpViewModel"

    def result(self) -> Shows:
        return Shows(HelpCentre.title, HelpCentre.search, HelpCentre.nothing)


class SearchHelp(Interaction):
    """Searches for words an article holds."""

    on = HelpCentre
    touches = (HelpCentre.search,)
    source = "lib/state/help/help_view_model.dart::HelpViewModel"

    def result(self) -> GoesTo:
        return GoesTo(HelpFound)


class OpenArticle(Interaction):
    """Opens one article of the list."""

    on = HelpFound
    touches = (HelpFound.article,)
    source = "lib/features/help/screens/help_screen.dart::HelpScreen"

    def result(self) -> GoesTo:
        return GoesTo(ArticlePage)


READING = (ArticlePage.back, ArticlePage.heading, ArticlePage.told, ArticlePage.helped, ArticlePage.question,
           ArticlePage.yes, ArticlePage.no)


class SayHelpful(Interaction):
    """Says the article helped. The service counts it once for each person."""

    on = ArticlePage
    touches = (ArticlePage.yes,)
    sent: Literal["counted", "refused"] = From(
        RateArticle, Unreachable, sends={"article_id": Article.id, "helpful": True},
        collapse={"counted": (ArticleRated,), "refused": (NotFound, NotNow, NoCredentials, ForgedToken, Unreachable)},
        code="lib/state/help/article_view_model.dart::ArticleViewModel")
    thanks = Part("text", "Thanks for the feedback.")
    wrong = Part("text", "Something went wrong: {reason}")
    source = "lib/features/help/screens/article_screen.dart::ArticleScreen"

    def result(self) -> Shows:
        match self.sent:
            case "counted":
                return Shows(*READING, self.thanks, disabled=(ArticlePage.yes, ArticlePage.no))
            case "refused":
                return Shows(*READING, self.wrong, disabled=())
            case _:
                assert_never(self.sent)


class LeaveArticle(Interaction):
    """Goes back to the articles that were found."""

    on = ArticlePage
    touches = (ArticlePage.back,)
    source = "lib/features/help/screens/article_screen.dart::ArticleScreen"

    def result(self) -> GoesTo:
        return GoesTo(HelpFound)
