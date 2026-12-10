from datetime import date

from ostler.book import Journey

from ..endpoints import ArchiveArticle, CreateArticle, GetArticle, PublishArticle, RateArticle, UpdateArticle
from ..fixtures import Edit, Vote, article, blank_body, blank_title, stranger, tagged, too_long_title, too_many_tags
from ..model.cast import ALEX, CASEY


class WrongTurnsWritingAnArticle(Journey):
    """Alex makes the mistakes an agent can make writing an article: no title, a title past two hundred characters,
    no body, a category the desk does not file tickets under, eleven tags. Each is turned away with its reason. Then
    the article goes in, with a tag typed twice kept once. Editing it to a blank title or an unknown category is
    refused too, publishing it twice or archiving it twice is refused the second time, and an id nobody issued is
    not found, for an agent and for a customer's vote alike."""

    def steps(self, today: date):
        yield CreateArticle(blank_title("wt"), by=ALEX)
        yield CreateArticle(too_long_title("wt"), by=ALEX)
        yield CreateArticle(blank_body("wt"), by=ALEX)
        yield CreateArticle(article("wt", category="printers"), by=ALEX)
        yield CreateArticle(too_many_tags(), by=ALEX)
        dock = tagged("wt", "wt", title="Restart a frozen dock")
        yield CreateArticle(dock, by=ALEX)
        yield UpdateArticle(Edit(dock, title="   "), by=ALEX)
        yield UpdateArticle(Edit(dock, category="printers"), by=ALEX)
        yield UpdateArticle(Edit(dock, tags=tuple(f"t{n}" for n in "0123456789a")), by=ALEX)
        yield RateArticle(Vote(dock, True), by=CASEY)
        yield PublishArticle(dock, by=ALEX)
        yield PublishArticle(dock, by=ALEX)
        yield ArchiveArticle(dock, by=ALEX)
        yield ArchiveArticle(dock, by=ALEX)
        nobody = stranger()
        yield GetArticle(nobody, by=ALEX)
        yield PublishArticle(nobody, by=ALEX)
        yield UpdateArticle(Edit(nobody, title="Anything"), by=ALEX)
        yield RateArticle(Vote(nobody, True), by=CASEY)
