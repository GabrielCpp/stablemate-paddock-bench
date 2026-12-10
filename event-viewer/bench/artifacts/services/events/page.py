"""The event list in a browser. Each reader signs in on the sign-in service's own form, as a person does, and the page
then reads the flag in the browser and asks the API for the events."""

from __future__ import annotations

from typing import Any

from ostler.book import Done, Environment
from ostler.book.browser import Browser
from ostler.book.pagesurface import PageSurface
from ostler.book.screen import Screen

LIST = '[data-testid="event-list"]'


class EventsPage(PageSurface):
    host = "web"

    def __init__(self, environment: Environment, screens: tuple[type[Screen], ...], passwords: dict[str, str]):
        super().__init__(environment, screens)
        self.passwords = passwords
        self.reader = ""

    def drive(self, environment: Environment, lang: str) -> Any:
        return Browser(environment.address(self.host), lang, locales=self.locales, trust_any_certificate=True)

    def restore(self) -> None:
        return None

    def open(self) -> None:
        if self.reader:
            self.show(self.reader)

    def perform(self, step: Any) -> Done:
        self.show(step.by.identity)
        return Done()

    def show(self, reader: str) -> None:
        """Opens the list signed in as `reader`. A reader other than the last one signs in afresh."""
        page = self.browser.page
        if reader != self.reader:
            self.browser.context.clear_cookies()
            page.goto(f"{self.browser.base}/config.js")
            page.evaluate("localStorage.clear()")
            self.reader = reader
        self.browser.open("/")
        page.locator(f"{LIST}, #username").first.wait_for()
        if page.locator("#username").is_visible():
            page.fill("#username", reader)
            page.fill("#password", self.passwords[reader])
            page.click('button[type="submit"]')
        page.locator(LIST).wait_for()
