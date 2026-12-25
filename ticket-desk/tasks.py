"""ticket-desk — the work-shaped fixture: a Svelte web monorepo, a Flutter app and a Go gRPC backend on DynamoDB."""

from __future__ import annotations

import json
import re
import shutil
import sys
import time
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[1]))  # code_review.py serves several benchmarks

import code_review
import defect_round
from paddock import Run, Score, score, step, task
from paddock.tasks import forensics as fx
from paddock.tasks import stablemate as sm
from paddock.tasks import replay
from paddock.tasks import tree

HERE = Path(__file__).resolve().parent

ELEMENTS = re.compile(r"^services\.\S+: (?P<elements>\d+) elements?, \d+ broken$", re.MULTILINE)

REPOS = {
    "customer-ui": "gamma",
    "it-portal": "gamma",
    **dict.fromkeys(
        ("mobile-gateway", "shared", "ticket", "user", "notifications", "asset", "sla", "knowledge", "attachment", "audit", "reporting"),
        "zeta",
    ),
}

for _name in ("book", "canary"):
    task(name=_name)

    @step(name="pin_config")
    def pin_config(run: Run) -> None:
        sm.pin_config(run)

    if _name == "book":

        @step(name="install_agents")
        def install_agents(run: Run) -> None:
            sm.install_agents(run)


def _book(run: Run) -> list[str]:
    return [*sm.uv_run(sm.stablemate_checkout(run), "ostler"), "ostler", "book"]


def _env(run: Run) -> list[str]:
    return [*sm.uv_run(sm.stablemate_checkout(run), "ostler"), "ostler", "env"]


def _elements(check_log: Path) -> int | None:
    told = ELEMENTS.search(check_log.read_text(encoding="utf-8"))
    return int(told["elements"]) if told else None


def _read(run: Run, step_name: str, file_name: str) -> dict[str, object]:
    path = run.artifacts.parent / step_name / file_name
    return json.loads(path.read_text(encoding="utf-8")) if path.is_file() else {}


def _stack_starts(run: Run) -> None:
    """Brings the stack of the round's repository up from nothing and down again, before any turn is paid for."""
    started = tree.launch(run, run.stage)
    code, copy = run.repos[str(run.inputs["repo"])], run.name.run_id("probe")
    try:
        run.cli(*_env(run), "up", "--copy", copy, cwd=code, env=started.env, check=True, timeout=1800)
    finally:
        run.cli(*_env(run), "down", "--copy", copy, cwd=code, env=started.env)


def _strip_markdown_book(run: Run) -> None:
    artifacts = run.repos["artifacts"]
    shutil.rmtree(artifacts / "docs" / "services")
    for book in sorted((artifacts / "services").glob("*/*")):
        if book.name not in ("stack", "systems"):
            shutil.rmtree(book)
    sm.git("add", "-A", "--", "docs/services", "services", cwd=artifacts)
    sm.git("-c", "user.name=bench", "-c", "user.email=bench@example.com", "commit", "--quiet", "--no-verify", "--amend",
           "-m", "chore: start from the artifacts with no service book", cwd=artifacts)
    sm.git("reflog", "expire", "--expire=now", "--all", cwd=artifacts)
    sm.git("gc", "--quiet", "--prune=now", cwd=artifacts)


def _write_book(run: Run) -> None:
    started = tree.launch(run, run.stage)
    code = run.repos[str(run.inputs["repo"])]
    service = str(run.inputs["service"])
    began = time.monotonic()
    done = run.cli(
        *sm.uv_run(sm.stablemate_checkout(run), "workhorse-workflows"),
        "workhorse-okf-book", "run", "python_book",
        "--run-id", run.name.run_id(service),
        "--profile", str(run.inputs["profile"]), "--runs-dir", str(run.artifacts / "runs"), "--config", str(started.config),
        "--params", json.dumps({"service": service, "kind": run.inputs["kind"], "source_folder": run.inputs["source_folder"], "repo_dir": str(code)}),
        cwd=code,
        env={**started.env, "AGENT_REPO_DIR": str(code)},
    )
    spent = {"minutes": (time.monotonic() - began) / 60, "exit": done.returncode}
    (run.artifacts / "spent.json").write_text(json.dumps(spent, indent=2), encoding="utf-8")


def _judge(run: Run) -> None:
    started = tree.launch(run, run.stage)
    code, artifacts = run.repos[str(run.inputs["repo"])], run.repos["artifacts"]
    service = str(run.inputs["service"])
    module = f"services.{run.inputs['repo']}.{service}"
    out = run.workdir("judge")
    check = run.cli(*_book(run), "check", module, "--app", str(code), cwd=artifacts, env=started.env)
    missing = run.cli(*_book(run), "missing", module, "--app", str(code), "--under", str(run.inputs["source_folder"]), cwd=artifacts, env=started.env)
    plays = [run.cli(*_book(run), "run", module, "--fresh-data", "--out", str(out / f"play-{number}"), cwd=artifacts, env=started.env)
             for number in (1, 2, 3)]
    run.cli(*_env(run), "down", cwd=code, env=started.env)
    exits = [played.returncode for played in plays]
    judged = {
        "check_exit": check.returncode,
        "missing_exit": missing.returncode,
        "run_exit": next((code for code in exits if code), 0),
        "run_exits": exits,
        "elements": _elements(check.log),
        "code_touched": sm.git("status", "--porcelain", cwd=code).strip(),
    }
    (run.artifacts / "judgement.json").write_text(json.dumps(judged, indent=2, sort_keys=True), encoding="utf-8")


def _key_reads(run_dir: Path) -> list[str]:
    """The archived files of this run that name the reference books or the Markdown books taken out of the stage."""
    marks = [f"{HERE.name}/{name}".encode() for name in ("books/services", "bench/artifacts/services", "bench/artifacts/docs/services")]
    return [path.relative_to(run_dir).as_posix() for path in sorted(run_dir.rglob("*"))
            if path.is_file() and not path.is_symlink() and any(mark in path.read_bytes() for mark in marks)]


def _flow_score(run: Run) -> Score:
    judged = _read(run, "judge_book", "judgement.json")
    spent = _read(run, "write_book", "spent.json")
    gates = {name: judged.get(f"{name}_exit") for name in ("check", "missing", "run")}
    found = sorted(path.parent for path in (run.artifacts.parent / "write_book" / "runs").glob("*/run.json"))
    flows = fx.flow_costs(found[-1]) if found else []
    share = fx.quota_share(found[-1]) if found else None
    lines = [*fx.flow_cost_lines(flows), *([fx.quota_line(share)] if share is not None else [])] if found else []
    usd = sum(float(str(row["usd"])) for row in flows)
    cost = f"${usd:.2f}, {spent.get('minutes', 0):.0f} min" if found else "cost: the launch left no run dir"
    count = judged.get("elements")
    listed = f"{count} elements" if count is not None else "no element count"
    exits = judged.get("run_exits") or []
    if len(set(exits)) > 1:
        lines.append(f"play exits differ: {', '.join(str(code) for code in exits)}")
    return Score(
        headline=f"check {gates['check']}, missing {gates['missing']}, run {gates['run']}, {listed}, {cost}",
        detail=tuple(lines),
        caveats=tuple(f"the round read the reference books: {name}" for name in (_key_reads(found[-1]) if found else [])),
        data={"judged": judged, "spent": spent, "flows": flows, "quota": share},
    )


BOOKS = {
    "book-flow": ("customer-ui", "page", REPOS["customer-ui"], "apps/customer-ui"),
    "book-flow-it-portal": ("it-portal", "page", REPOS["it-portal"], "apps/it-portal"),
    "book-flow-mobile-gateway": ("mobile-gateway", "http", REPOS["mobile-gateway"], "mobile-gateway"),
    **{f"book-flow-{name}": (name, "grpc", REPOS[name], name)
       for name in ("ticket", "user", "notifications", "asset", "sla", "knowledge", "attachment", "audit", "reporting")},
}

FLOWS = {
    **{name: (*row, "claude") for name, row in BOOKS.items()},
    "book-flow-codex": (*BOOKS["book-flow"], "codex"),
    "book-flow-ticket-codex": (*BOOKS["book-flow-ticket"], "codex"),
}

for _task, (_service, _kind, _repo, _folder, _profile) in FLOWS.items():
    task(name=_task, config={"default_cli": _profile}, lock="ticket-desk-stack",
         inputs={"service": _service, "kind": _kind, "repo": _repo, "source_folder": _folder, "profile": _profile})

    @step(name="pin_config")
    def pin_config_flow(run: Run) -> None:
        sm.pin_config(run)

    @step(name="install_agents")
    def install_agents_flow(run: Run) -> None:
        sm.install_agents(run)

    @step(name="stack_starts")
    def stack_starts(run: Run) -> None:
        _stack_starts(run)

    @step(name="strip_markdown_book")
    def strip_markdown_book(run: Run) -> None:
        _strip_markdown_book(run)

    @step(name="write_book")
    def write_book_flow(run: Run) -> None:
        _write_book(run)

    @step(name="judge_book")
    def judge_flow(run: Run) -> None:
        _judge(run)

    @score()
    def flow_score(run: Run) -> Score:
        return _flow_score(run)


HUNTS = {
    "qa-plain": {"books": False, "source": False},
    "qa-books": {"books": True, "source": False},
    "qa-plain-source": {"books": False, "source": True},
    "qa-books-source": {"books": True, "source": True},
}

for _task, _given in {"qa-key": {}, **HUNTS}.items():
    task(name=_task, lock="ticket-desk-stack", inputs=_given)

    @step(name="pin_config")
    def pin_config_qa(run: Run) -> None:
        sm.pin_config(run)

    if _task == "qa-key":

        @step(name="prove")
        def prove(run: Run) -> None:
            defect_round.prove_key(run)

        @score()
        def key_score(run: Run) -> Score:
            return defect_round.score_key(run)

    else:

        @step(name="hunt")
        def hunt(run: Run) -> None:
            defect_round.hunt(run)

        @step(name="match")
        def match(run: Run) -> None:
            defect_round.match(run)

        @score()
        def hunt_score(run: Run) -> Score:
            return defect_round.score_hunt(run)


code_review.declare(defect_round.REVIEWED)

WITHDRAW = "BENC-01KZAS3E28JT97KB6CQ643DZVM"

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
}

STORY = replay.Fixture(
    app="ticket-desk",
    pins=(replay.Pin(story=WITHDRAW, commits={"story": {"artifacts": "HEAD", "zeta": "HEAD"}}, book_from="HEAD"),),
    flows=("story",),
    budget_s=7200.0,
)

task(name="two-services", config={"default_cli": "claude", "profiles": {"claude": LIBRARY}}, lock="ticket-desk-stack")


@step(name="pin_config")
def pin_config_story(run: Run) -> None:
    sm.pin_config(run)


@step(name="stamp_books")
def stamp_books(run: Run) -> None:
    """Mark the committed books as read against the staged services, because QA skips a book nobody read."""
    zeta, artifacts = run.repos["zeta"], run.repos["artifacts"]
    launch = tree.launch(run, run.stage)
    for module in ("services.zeta.ticket", "services.zeta.mobile_gateway"):
        run.cli(*_book(run), "stamp", module, "--app", str(zeta), "--audited", cwd=zeta, env=launch.env,
                log_name=f"stamp-{module}", timeout=300, check=True)
    sm.git("add", "--all", cwd=artifacts)
    sm.git("-c", "user.name=benchmark", "-c", "user.email=benchmark@example.com", "commit", "--quiet", "--allow-empty",
           "--message", "docs: mark the books as read against the services", cwd=artifacts)


@step(name="build_story")
def build_story(run: Run) -> None:
    replay.run_round(run, STORY)


@score()
def story_score(run: Run) -> Score:
    return replay.score_round(run)
