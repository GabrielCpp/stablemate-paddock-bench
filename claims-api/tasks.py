"""claims-api — what does the QA lane have left to hold on to when there is no screen?"""

from __future__ import annotations

from paddock import Run, Score, score, step, task
from paddock.tasks import frozenapp as pd
from paddock.tasks import stablemate as sm

task(name="claims-api-qa")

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
