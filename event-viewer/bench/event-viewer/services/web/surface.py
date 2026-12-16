"""The web service as a play reaches it: the API its server gives the browser, and the page the browser shows."""

from __future__ import annotations

from typing import Any

from ostler.book import Actor, Bearer, Client, Environment, HttpSurface
from ostler.book.screen import Interaction, Phase, Screen, Viewport

from ..shared.cast import ALICE
from ..shared.sign_in import SignIn
from .ui.event_list.screen import EventList
from .ui.page import EventsPage


def plain(body: object) -> str:
    return body.decode().strip() if isinstance(body, bytes) else str(body)


class Web(HttpSurface):
    host = "web"
    calls = {"/api": "web"}

    def __init__(self, environment: Environment):
        self.sign_in = SignIn(environment)
        password = self.sign_in.place.alice
        address = environment.address("web")
        super().__init__(Client(address, hosts={"web": address}, message_of=plain))
        self.client.hold(ALICE, Bearer(), self.sign_in.signed_in(ALICE.identity, password))
        self.passwords = {ALICE.identity: password}
        self.page = EventsPage(environment, (EventList,), self.passwords)

    def start(self) -> None:
        self.page.start()

    def stop(self) -> None:
        self.page.stop()
        super().stop()

    def restore(self) -> None:
        return None

    def perform(self, request: Any) -> Any:
        return self.page.perform(request) if isinstance(request, Interaction) else super().perform(request)

    def express(self, request: Any, outcome: Any) -> Any:
        return None if isinstance(request, Interaction) else super().express(request, outcome)

    def phase_faults(self, screen: type[Screen], phase: Phase, states: Any) -> list[str]:
        return self.page.phase_faults(screen, phase, states)

    def arrive(self, screen: type[Screen]) -> bool | None:
        return self.page.arrive(screen)

    def on(self, screen: type[Screen]) -> bool | None:
        return self.page.on(screen)

    @property
    def viewport(self) -> Viewport | None:
        return self.page.viewport

    def fit(self, viewport: Viewport | None) -> None:
        self.page.fit(viewport)

    def strays(self) -> list[str]:
        return self.page.strays()

    def fresh_account(self, actor: Actor) -> Actor:
        return self.sign_in.fresh_account(actor, self.client, self.passwords)
