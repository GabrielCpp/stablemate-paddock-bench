"""expense-split — does a review loop converge, on a fixture that has no answer key."""

from __future__ import annotations

from paddock import Run, Score, score, step, task
from paddock.tasks import replay
from paddock.tasks import stablemate as sm

OPENCODE = {
    "default_cli": "opencode",
    "profiles": {
        "opencode": {
            "powers": {
                "high": {
                    "model": "openai/gpt-5.6-terra",
                },
                "max": {
                    "model": "openai/gpt-5.6-sol",
                },
                "ultra": {
                    "model": "openai/gpt-5.6-sol",
                },
                "medium": {
                    "model": "openai/gpt-5.6-terra",
                },
                "low": {
                    "model": "openai/gpt-5.6-terra",
                },
            },
            "default": {
                "model": "openai/gpt-5.6-terra",
            },
        },
    },
    "qa_tools": {
        "jq": {
            "command": "jq",
            "description": "the jq CLI, for reading a durable store file as evidence that a write persisted",
        },
        "make": {
            "command": "make",
            "description": "the make CLI, for driving a repo's own documented build and plan targets",
        },
    },
}

task(
    name="expense-split",
    config=OPENCODE,
)


FIXTURE = replay.Fixture(
    app="expense-split",
    pins=(
        replay.Pin(story="create-group", commits={"qa": "b3b0e0c", "docs": "e1b9785"}),
        replay.Pin(story="group-membership", commits={"qa": "a4b70c2", "docs": "a4b70c2"}),
        replay.Pin(story="expense-record", commits={"qa": "b0464ec", "docs": "b8b3ffc"}),
        replay.Pin(story="expense-list", commits={"qa": "c0478a9", "docs": "c0478a9"}),
        replay.Pin(story="balance-settlement", commits={"qa": "99fff2b", "docs": "321d39a"}),
    ),
    backfill_dependencies=True,
    packs=("stablemate",),
)


@step()
def pin_config(run: Run) -> None:
    sm.pin_config(run)


@step()
def trials(run: Run) -> None:
    replay.run_round(run, FIXTURE)


@score()
def grade(run: Run) -> Score:
    return replay.score_round(run)
