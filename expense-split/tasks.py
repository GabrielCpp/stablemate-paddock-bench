"""Does the coder converge when it builds a whole story, cold, on a service that already has a book?

There is no answer key. The score is how each build ended, its repairs, its questions and its cost.
"""

from __future__ import annotations

from paddock import Run, Score, score, step, task
from paddock.tasks import replay, tree
from paddock.tasks import stablemate as sm

import solo

APP = "expense-split"
BOOK = "services.expense_split.api"
WHO = ("-c", "user.name=benchmark", "-c", "user.email=benchmark@example.com")
STORIES = {"expense-list": "BENC-01KYX0D5FR0Z0FWH31XRVF3QT0", "balance-settlement": "BENC-01KYX0KQZJ1W3B35EVBW6602BA"}

LIBRARY = {
    "cli": "claude",
    "powers": {
        "high": {"model": "claude-sonnet-5-6", "effort": "high"},
        "max": {"model": "claude-opus-5-6", "effort": "high"},
        "ultra": {"model": "claude-opus-5-6", "effort": "high"},
        "medium": {"model": "claude-sonnet-5-6", "effort": "medium"},
        "low": {"model": "claude-haiku-5-5", "effort": "medium"},
    },
    "default": {"model": "claude-sonnet-5-6", "effort": "medium"},
    "delegates": {"lookup": {"model": "claude-haiku-5-5"}, "worker": {"model": "claude-sonnet-5-6"}},
}

FIXTURE = replay.Fixture(
    app=APP,
    pins=tuple(replay.Pin(story=story, commits={"story": {APP: "HEAD"}}, book_from="HEAD") for story in STORIES.values()),
    flows=("story",),
    budget_s=7200.0,
    packs=("stablemate",),
)


def pin_config(run: Run) -> None:
    sm.pin_config(run)


def install_agents(run: Run) -> None:
    """Commit the service's agent files, so a worktree of it opens with them and the story's branch does not add them."""
    sm.install_agents(run)
    sm.install_agents(run)  # the first install writes its .gitignore lines in another order than every later one
    sm.git("add", "--all", cwd=run.repos[APP])
    sm.git(*WHO, "commit", "--quiet", "--no-verify", "--message", "chore: install the agent files of this stablemate", cwd=run.repos[APP])


def stamp_book(run: Run) -> None:
    """Mark the committed book as read against the staged service, because QA skips a book nobody read."""
    app, artifacts = run.repos[APP], run.repos["artifacts"]
    launch = tree.launch(run, run.stage)
    run.cli(*sm.uv_run(sm.stablemate_checkout(run), "ostler"), "ostler", "book", "stamp", BOOK, "--app", str(app), "--audited",
            cwd=app, env=launch.env, log_name="stamp", timeout=300, check=True)
    sm.git("add", "--all", cwd=artifacts)
    sm.git(*WHO, "commit", "--quiet", "--message", "docs: mark the book as read against the service", cwd=artifacts)


def trials(run: Run) -> None:
    replay.run_round(run, FIXTURE)


def grade(run: Run) -> Score:
    return replay.score_round(run)


for name, cli, only in (
    ("expense-split", "opencode", []),
    ("expense-split-claude", "claude", []),
    ("expense-split-codex", "codex", []),
    ("expense-split-probe-claude", "claude", [STORIES["expense-list"]]),
):
    task(name=name, config={"default_cli": cli}, inputs={"stories": only})
    step()(pin_config)
    step()(install_agents)
    step()(stamp_book)
    step()(trials)
    score()(grade)

for name, play, ruler in (("versus-coder", trials, grade), ("versus-solo", lambda run: solo.play(run, FIXTURE), solo.grade)):
    task(
        name=name,
        config={"default_cli": "claude", "profiles": {"claude": LIBRARY}},
        inputs={"stories": [STORIES["balance-settlement"]]},
    )
    step()(pin_config)
    step()(install_agents)
    step()(stamp_book)
    step(name="play")(play) if name == "versus-solo" else step()(play)
    score()(ruler)
