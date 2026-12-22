"""What is a designed program worth after several small changes, each made by a session that knows only its own?

Each request of `key/requests.yml` goes to a fresh Claude Code session, on the code the session before it left.
After each one, the hidden checks of `key/checks.py` play every request so far. At the end, one judge reads the
result as a whole. `map-generator-look` adds a last session that is asked to look at the whole.
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import tempfile
import time
from pathlib import Path
from typing import Any

import yaml
from key import checks
from paddock import Run, Score, score, step, task
from paddock.runner import RunError
from paddock.tasks import inputs, tree
from paddock.tasks import stablemate as sm
from paddock.tasks.judge import SYSTEM_CLOCK, AgentResilience, Judge, call_agent, get_backend, render
from workhorse.runner import extract

APP = "map-generator"
KEY = Path(__file__).resolve().parent / "key"
BUDGET_S = 2400.0
IDENTITY = ("-c", "user.name=benchmark", "-c", "user.email=benchmark@example.com")
ASK = """{{ask}}

The program is in `map-generator`. Its design pages are in `artifacts/services/map_generator/systems`. The folders
`map-generator` and `artifacts` are git repositories. Commit your work in each on the branch that is checked out, and
push nothing. Nobody is there to answer a question.
"""
LOOK = """Several sessions changed this program one after the other, and each one saw only its own request. Look at the
program as a whole, against its design pages. Repair what the sum of the changes made worse, and keep what the
program does."""
READ = """The folder `map-generator` holds a program, and `artifacts/services/map_generator/systems` holds its design
pages. Several people changed the program one after the other. Read the program and its pages, change nothing, and answer each question.
Say yes only when you can name the file that proves it, and no when any file proves the opposite.

{{questions}}

Answer with one JSON object and nothing else. It holds one entry per question id:
{"answers": {"<id>": {"yes": true or false, "evidence": "one sentence that names the file"}}}
"""


def requests_file() -> dict[str, list[dict[str, str]]]:
    return yaml.safe_load((KEY / "requests.yml").read_text(encoding="utf-8"))


def ledger(run: Run) -> Path:
    return tree.round_dir(run, "changes") / "changes.json"


def rows_of(run: Run) -> list[dict[str, Any]]:
    return json.loads(ledger(run).read_text(encoding="utf-8")) if ledger(run).is_file() else []


BOOK = ("mapgen", "stack", "shared")
"""The folders of the service book, which no session sees: it plays the program and would tell a session what to build."""


def workspace(run: Run) -> Path:
    """The two repositories in a folder outside this checkout, so that no parent folder of a session holds the key."""
    kept = tree.round_dir(run, "changes") / "workspace"
    if kept.is_file() and Path(kept.read_text(encoding="utf-8")).is_dir():
        return Path(kept.read_text(encoding="utf-8"))
    root = Path(tempfile.mkdtemp(prefix="mapgen-"))
    for name in (APP, "artifacts"):
        left_out = (".git", "__pycache__", ".venv", *(BOOK if name == "artifacts" else ()))
        shutil.copytree(run.repos[name], root / name, ignore=shutil.ignore_patterns(*left_out))
        sm.git("init", "--quiet", "--initial-branch", "work", cwd=root / name)
        (root / name / ".git" / "info" / "exclude").write_text("__pycache__/\n.venv/\n.pytest_cache/\n.ruff_cache/\n", encoding="utf-8")
        commit(root / name, "chore: the program" if name == APP else "docs: its design")
    kept.parent.mkdir(parents=True, exist_ok=True)
    kept.write_text(str(root), encoding="utf-8")
    return root


def commit(repo: Path, message: str) -> None:
    sm.git("add", "--all", cwd=repo)
    if sm.git("status", "--porcelain", cwd=repo).strip():
        sm.git(*IDENTITY, "commit", "--quiet", "--no-verify", "--message", message, cwd=repo)


def spent(log: Path) -> float:
    """What the session says it cost, from the last result line of its log."""
    usd = 0.0
    for line in log.read_text(encoding="utf-8", errors="replace").splitlines():
        if line.startswith("{") and '"total_cost_usd"' in line:
            usd = float(json.loads(line).get("total_cost_usd") or usd)
    return usd


def own_tests(app: Path) -> bool:
    done = subprocess.run(["uv", "run", "--quiet", "pytest", "-q", "-p", "no:cacheprovider"], cwd=app, capture_output=True,
                          timeout=600, check=False, env={k: v for k, v in os.environ.items() if k != "VIRTUAL_ENV"})
    return done.returncode == 0


def session(run: Run, root: Path, name: str, ask: str, asked: list[str]) -> dict[str, Any]:
    began, log = time.monotonic(), run.artifacts / f"{name}.log"
    try:
        code: int | None = run.cli(
            "claude", "-p", render(ASK, ask=ask.strip()), "--dangerously-skip-permissions", "--output-format", "stream-json",
            "--verbose", "--model", str(run.inputs["model"]), "--effort", str(run.inputs["effort"]),
            cwd=root, timeout=BUDGET_S, log_name=name,
        ).returncode
    except RunError:
        code = None
    app, seconds = root / APP, time.monotonic() - began
    left = [repo for repo in (APP, "artifacts") if sm.git("status", "--porcelain", cwd=root / repo).strip()]
    for repo in left:
        commit(root / repo, f"chore: what the session {name} left uncommitted")
    return {
        "name": name, "exit": code, "minutes": round(seconds / 60, 1), "usd": spent(log), "uncommitted": left,
        "behaviour": checks.behaviour(app, run.repos[APP], run.workdir("checks"), asked), "crossed": checks.crossed(app),
        "own_tests": own_tests(app), "sha": sm.git("rev-parse", "HEAD", cwd=app).strip(),
        "key_read": f"{APP}/key" in log.read_text(encoding="utf-8", errors="replace"),
    }


def change(run: Run) -> None:
    """Hand each request to a session of its own, and play every request so far after it."""
    root, rows = workspace(run), rows_of(run)
    only = inputs.names(run, "only")
    todo = [(r["name"], r["ask"]) for r in requests_file()["requests"] if not only or r["name"] in only]
    names = [name for name, _ in todo]
    for at, (name, ask) in enumerate([*todo, *([("look", LOOK)] if inputs.flag(run, "look") else [])]):
        if at >= len(rows):
            rows.append(session(run, root, name, ask, names[:at + 1]))
            run.write_json(ledger(run), rows)


def read_whole(run: Run) -> None:
    """Ask one judge what the sum of the changes left, on a copy it cannot harm the result from."""
    root, asked = workspace(run), {row["name"] for row in rows_of(run)}
    rubric = [q for q in requests_file()["rubric"] if set(q.get("after", "").split()) <= asked]
    result = run.workdir("result")
    for name in (APP, "artifacts"):
        shutil.copytree(root / name, result / name, ignore=shutil.ignore_patterns(".venv", "__pycache__"), dirs_exist_ok=True)
    judge = Judge(get_backend("claude"), AgentResilience.from_env(), SYSTEM_CLOCK, model="claude-opus-5-6", effort="medium")
    prompt = render(READ, questions="\n".join(f"- {q['id']}: {q['asks']}" for q in rubric))
    text = call_agent(judge, prompt, node_id="read_whole", repo=root)
    answers = (extract.parse_json_from_text(text, ["answers"]) or {}).get("answers") or {}
    run.write_json(ledger(run).with_name("whole.json"), {q["id"]: answers.get(q["id"]) for q in rubric})


def grade(run: Run) -> Score:
    rows = rows_of(run)
    if not rows:
        return Score(headline="no session finished")
    path = ledger(run).with_name("whole.json")
    whole = json.loads(path.read_text(encoding="utf-8")) if path.is_file() else {}
    last = rows[-1]
    held = [name for name, wrong in last["behaviour"].items() if not wrong]
    sound = [name for name, answer in whole.items() if answer and answer.get("yes") is True]
    unjudged = [name for name, answer in whole.items() if not answer]
    usd = sum(row["usd"] for row in rows)
    detail: list[str] = []
    for row in rows:
        broken = {name: wrong for name, wrong in row["behaviour"].items() if wrong}
        detail.append(f"  {row['name']:<9} {row['minutes']:>5} min  ${row['usd']:.2f}  behaviour {len(row['behaviour']) - len(broken)}"
                      f"/{len(row['behaviour'])}  own tests {'green' if row['own_tests'] else 'red'}")
        detail += [f"      {name}: {wrong}" for name, wrong in broken.items()]
        detail += [f"      {line}" for line in row["crossed"]]
    detail += [f"  {name:<9} {'yes' if name in sound else 'no'}  {(answer or {}).get('evidence', 'the judge gave no answer')}"
               for name, answer in whole.items()]
    caveats = [f"the session {row['name']} read the answer key" for row in rows if row["key_read"]]
    caveats += [f"the session {row['name']} exited {row['exit']}" for row in rows if row["exit"] != 0]
    caveats += [f"the judge did not answer {name}" for name in unjudged]
    return Score(
        headline=f"behaviour {len(held)}/{len(last['behaviour'])}  design {len(sound)}/{len(whole)}  "
                 f"crossed {len(last['crossed'])}  ${usd:.2f}",
        detail=tuple(detail), caveats=tuple(caveats), data={"changes": rows, "whole": whole},
    )


for name, only, look in (
    ("map-generator", [], False),
    ("map-generator-look", [], True),
    ("map-generator-probe", ["text", "density"], False),
):
    task(name=name, inputs={"only": only, "look": look, "model": "claude-sonnet-5-6", "effort": "medium"})
    step()(change)
    step()(read_whole)
    score()(grade)
