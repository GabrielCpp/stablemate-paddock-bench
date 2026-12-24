"""One Claude session that takes a story from a grill to its QA, on the checkout a coder trial starts from."""

from __future__ import annotations

import json
import time
from pathlib import Path
from typing import Any

from paddock import Run, Score
from paddock.tasks import replay, tree
from paddock.tasks import stablemate as sm

MODEL = "claude-opus-5-6"
ROUNDS = 4
SETTLED = "FRONTIER EMPTY"
STORY = "the story {story} (`ostler path story {story}` prints its file)"
GRILL = (
    "/grill " + STORY + ". Grill me on how to build it. Write no code yet. "
    f"When no question is left, print the summary and end with the line {SETTLED}."
)
ANSWER = (
    "Where the story, the book or the repo's rules settle a question, follow them. "
    "Everywhere else, take your own recommendation. Go on with the next round, "
    f"or print the summary and end with the line {SETTLED}."
)
PHASES = (
    ("plan", "We share the understanding. Write the implementation plan for " + STORY + " as `plan.md` in the story's folder. Write no code yet."),
    ("implement", "Implement the plan in full, with its tests, and commit it on a branch named `story/{story}`. Follow the repo's rules for when a story is done."),
    ("review", "/code-review high main...HEAD"),
    ("fix", "Fix every finding of that review that holds, say why you leave any other, and commit."),
    ("qa", "/plan-qa " + STORY + ". The DEV environment is the local stack of this service, which you start yourself."),
    ("qa-run", "Now run that QA plan step by step against the running stack and save its evidence. Fix each defect it shows, commit, and play the failed steps again. Stop the stack at the end and report the verdict of each acceptance criterion."),
)


def _turn(run: Run, launch: tree.Launch, repo: Path, phase: str, prompt: str, session: str) -> dict[str, Any]:
    argv = ["env", f"STABLEMATE_CONFIG={launch.config}", "claude", "-p", prompt, "--model", MODEL, "--output-format", "json", "--dangerously-skip-permissions"]
    if session:
        argv += ["--resume", session]
    started = time.time()
    done = run.cli(*argv, cwd=repo, env=launch.env, log_name=f"solo-{phase}", timeout=7200)
    row: dict[str, Any] = {"phase": phase, "rc": done.returncode, "started": started, "wall_s": time.time() - started}
    printed = [line for line in done.log.read_text(encoding="utf-8").splitlines() if line.startswith("{")]
    if not printed:
        raise sm.TrialError(f"the {phase} turn printed no result; log: {done.log}")
    told = json.loads(printed[-1])
    keep = ("session_id", "result", "is_error", "num_turns", "total_cost_usd", "duration_api_ms", "modelUsage")
    return {**row, **{key: told.get(key) for key in keep}}


def play(run: Run, fixture: replay.Fixture) -> None:
    ledger = tree.round_dir(run, "trials") / "solo.json"
    ledger.parent.mkdir(parents=True, exist_ok=True)
    rows: list[dict[str, Any]] = []
    checkout = sm.stablemate_checkout(run)
    for pin, flow in replay.plan_round(run, fixture):
        run_id = f"solo-{run.name.n}-{pin.story}"
        root = replay.checkout(run, fixture, pin, flow, run.workdir(run_id) / fixture.app, sm.farrier_install(run, checkout, run_id))
        launch, repo, session = tree.launch(run, root), root / fixture.app, ""

        def turn(phase: str, prompt: str) -> dict[str, Any]:
            row = {"story": pin.story, **_turn(run, launch, repo, phase, prompt.format(story=pin.story), session)}
            rows.append(row)
            run.write_json(ledger, rows)
            if row["rc"] or row["is_error"]:
                raise sm.TrialError(f"the {phase} turn failed: {str(row['result'])[:300]}")
            return row

        said = turn("grill-1", GRILL)
        session = str(said["session_id"])
        for number in range(2, ROUNDS + 1):
            if SETTLED in str(said["result"]):
                break
            said = turn(f"grill-{number}", ANSWER)
        for phase, prompt in PHASES:
            turn(phase, prompt)


def grade(run: Run) -> Score:
    ledger = tree.round_dir(run, "trials") / "solo.json"
    rows = json.loads(ledger.read_text(encoding="utf-8")) if ledger.is_file() else []
    wall = sum(row["wall_s"] for row in rows) / 60
    spent: dict[str, float] = {}
    detail = []
    for row in rows:
        session, so_far = str(row["session_id"]), row["total_cost_usd"] or 0
        turn_cost = so_far - spent.get(session, 0)  # a resumed session reports its running total
        spent[session] = so_far
        detail.append(f"  {row['phase']:<10} {row['wall_s'] / 60:5.1f}m  ${turn_cost:.2f}")
    cost = sum(spent.values())
    return Score(headline=f"{len(rows)} turn(s)  {wall:.0f}m  ${cost:.2f}", detail=tuple(detail), data={"turns": rows})
