from __future__ import annotations

from dataclasses import dataclass

from ostler.book import Action, Actor, Show

from ...model.state import EventLog


@dataclass(frozen=True)
class Alive:
    status: str = "ok"


class CheckHealth(Action[None, EventLog]):
    """Whoever runs the API asks whether its process answers."""

    @staticmethod
    def reduce(a: None, s: EventLog, by: Actor | None) -> Show:
        return Show(Alive())
