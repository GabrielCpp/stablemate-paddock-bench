"""claims-api — what does the QA lane have left to hold on to when there is no screen?"""

from __future__ import annotations

from paddock import Run, Score, score, step, task
from paddock.tasks import frozenapp as pd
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
    name="claims-api-qa",
    config=OPENCODE,
)


FIXTURE = pd.Fixture(
    app="data",
    repo_dir="claims-api",
    leverage=("obligations", "journeys", "sensitivity"),
)


@step()
def pin_config(run: Run) -> None:
    sm.pin_config(run)


@step()
def trials(run: Run) -> None:
    pd.run_round(run, FIXTURE)


@score()
def grade(run: Run) -> Score:
    return pd.score_round(run, FIXTURE)
