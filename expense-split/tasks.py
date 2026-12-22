"""Does the coder converge when it builds a whole story, cold, on a service that already has a book?

There is no answer key. The score is the laps, the escalations, the exits and the cost of each build.
"""

from __future__ import annotations

from paddock import Run, Score, score, step, task
from paddock.tasks import replay
from paddock.tasks import stablemate as sm

APP = "expense-split"
STORIES = ("expense-list", "balance-settlement")

FIXTURE = replay.Fixture(
    app=APP,
    pins=tuple(replay.Pin(story=story, commits={"story": {APP: "HEAD"}}, book_from="HEAD") for story in STORIES),
    flows=("story",),
    budget_s=7200.0,
    packs=("stablemate",),
)


def pin_config(run: Run) -> None:
    sm.pin_config(run)


def trials(run: Run) -> None:
    replay.run_round(run, FIXTURE)


def grade(run: Run) -> Score:
    return replay.score_round(run)


for name, cli, only in (
    ("expense-split", "opencode", []),
    ("expense-split-claude", "claude", []),
    ("expense-split-codex", "codex", []),
    ("expense-split-probe-claude", "claude", ["expense-list"]),
):
    task(name=name, config={"default_cli": cli}, inputs={"stories": only})
    step()(pin_config)
    step()(trials)
    score()(grade)
