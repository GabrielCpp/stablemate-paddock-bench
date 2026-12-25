"""claims-api: does QA catch a behaviour that breaks its story, on a service with no screen?

`claims-api-key` spends no model money. It proves the answer key: the book is green on the clean
service and red on each planted defect. The `qa` and `probe` tasks run QA on the same defects, and `review`
has one agent find them by reading the code against the book.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[1]))  # code_review.py serves several benchmarks

import code_review
import qa_round
from paddock import Run, Score, score, step, task
from paddock.tasks import stablemate as sm

PROBE = ["clean-claims-tenancy", "C3"]


def pin_config(run: Run) -> None:
    sm.pin_config(run)


def trials(run: Run) -> None:
    qa_round.run_round(run)


def match(run: Run) -> None:
    qa_round.match_findings(run, cli="claude", model="claude-sonnet-5-5", effort="medium")


def grade(run: Run) -> Score:
    return qa_round.score_round(run)


task(name="claims-api-key")
step()(pin_config)


@step()
def prove(run: Run) -> None:
    qa_round.prove_key(run)


@score()
def key_holds(run: Run) -> Score:
    return qa_round.score_key(run)


for name, cli, only in (
    ("claims-api-qa", "opencode", []),
    ("claims-api-qa-claude", "claude", []),
    ("claims-api-qa-codex", "codex", []),
    ("claims-api-probe-claude", "claude", PROBE),
):
    task(name=name, config={"default_cli": cli}, inputs={"only": only})
    step()(pin_config)
    step()(trials)
    step()(match)
    score()(grade)

code_review.declare(qa_round.REVIEWED)
