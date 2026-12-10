"""What an admin sends to produce a report now. `run` is the base factory; with no recipients the report goes to the
admin who ran it."""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass
from typing import Any

from ostler.book import Actor, Fixture

from ..model.records import KINDS


@dataclass(eq=False)
class Run(Fixture):
    kind: str | None = None
    recipients: list[str] | None = None
    id: str | None = None

    def __str__(self) -> str:
        return f"a {self.kind or '(no kind)'} report now"

    @classmethod
    def examples(cls, state: Any, by: Actor | None) -> Iterable[Run]:
        for kind in KINDS:
            yield run(kind)


def run(kind: str = "workload", recipients: tuple[str, ...] = ()) -> Run:
    return Run(kind=kind, recipients=list(recipients) or None)
