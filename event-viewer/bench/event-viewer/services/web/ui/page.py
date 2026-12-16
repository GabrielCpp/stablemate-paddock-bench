"""The event list in a browser. Each reader signs in on the sign-in service's own form, as a person does, and the page
then reads the flag in the browser and asks the API for the events."""

from __future__ import annotations

from typing import Any

from ostler.book import Done, Environment
from ostler.book.browser import Browser
from ostler.book.pagesurface import PageSurface
from ostler.book.screen import Screen

from ...shared.sign_in import place_of
from ..model.records import Line

LIST = '[data-testid="event-list"]'
BUILT_FOR = "http://localhost:5173"


class EventsPage(PageSurface):
    host = "web"

    def __init__(self, environment: Environment, screens: tuple[type[Screen], ...], passwords: dict[str, str]):
        super().__init__(environment, screens)
        self.passwords = passwords
        self.reader = ""

    def drive(self, environment: Environment, lang: str) -> Any:
        """The sign-in service returns a reader only to the address it lists, so a local page is opened there."""
        web = environment.address(self.host)
        if "sign-in" in environment.hosts:
            return Browser(web, lang, locales=self.locales)
        sign_in = place_of(environment)
        return Browser(BUILT_FOR, lang, locales=self.locales, trust_any_certificate=True,
                       built_for={BUILT_FOR: web, f"https://{sign_in.host}": sign_in.address})

    def restore(self) -> None:
        return None

    def open(self) -> None:
        if self.reader:
            self.show(self.reader)

    def perform(self, step: Any) -> Done:
        self.show(step.by.identity)
        return Done(self.line(step.of.id) if step.of.id else None)

    def line(self, event: str) -> Line:
        """The row of the event as it reads, once the page has asked for the events often enough to hold it."""
        row = self.browser.page.locator(f'[data-testid="event-row"][data-id="{event}"]')
        row.wait_for()
        detail = row.locator('[data-testid="event-detail"]')
        return Line(event, row.locator('[data-testid="event-type"]').inner_text(),
                    row.locator('[data-testid="event-source"]').inner_text(),
                    detail.inner_text() if detail.count() else "")

    def show(self, reader: str) -> None:
        """Opens the list signed in as `reader`. A reader other than the last one signs in afresh."""
        page = self.browser.page
        if reader != self.reader:
            self.browser.context.clear_cookies()
            page.goto(f"{self.browser.base}/_app/version.json")
            page.evaluate("localStorage.clear()")
            self.reader = reader
        self.browser.open("/")
        page.locator(f"{LIST}, #username").first.wait_for()
        if page.locator("#username").is_visible():
            page.fill("#username", reader)
            page.fill("#password", self.passwords[reader])
            page.click('button[type="submit"]')
        page.locator(LIST).wait_for()
