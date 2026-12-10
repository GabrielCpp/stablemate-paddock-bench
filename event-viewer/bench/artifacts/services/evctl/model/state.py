from __future__ import annotations

from ostler.book import State


class Shell(State):
    """evctl keeps nothing of its own: what it lists lives in the events API, and what it sends travels on the bus."""

    def rows(self) -> tuple[object, ...]:
        return ()

    def row(self, entity: object) -> object:
        return entity


def stage(model: Shell) -> str:
    return "ready"
