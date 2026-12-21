"""event-viewer: does a book prove the outside services an app leans on, through the stand-in?

The data is the event viewer, four services in one repository, each with a book of its own. `viewer` is one
Go program: it serves the API that lists the newest events, and handles the queue that EventBridge feeds.
`web` is the SvelteKit page over it. `evctl` is the command-line tool that lists and sends events. `infra` is
the terraform that deploys them, on floci locally. Sign-in goes through zeroauthy and the LaunchDarkly flag
`show-event-detail` hides a column. The committed books are the answer key, one set of dependencies each.

`gold` holds the committed books against the code, plays them on a stack of their own and scores the findings. It
is the baseline a written book is held against, and the check that the stack still comes up.
`book-viewer` deletes every book, has the okf-book workflow write the viewer's book from the code, then plays
it the same way. Its headline gives what the written book played and the findings left in it.
`catch-up` stamps the committed books, then commits the three code changes of `changes/` one at a time and runs
the okf-book catch-up after each. It scores which books the run rewrote against what `CHANGES` expects.
"""

from __future__ import annotations

import json
import os
import re
import shutil
import time
from pathlib import Path

from paddock import Run, Score, score, step, task
from paddock.errors import RoundInterrupted
from paddock.tasks import forensics as fx
from paddock.tasks import stablemate as sm

BOOKS = tuple(f"services.event-viewer.{name}" for name in ("web", "viewer", "evctl", "infra"))

CHANGES = {
    "shorter-list": {
        "subject": "feat: list the 10 newest events and reword the unknown command",
        "rewrites": ("viewer", "evctl"),
        "gone": (r"\b20 newest", r"evctl knows list, send and new-key"),
        "holds": {"viewer": r"\b10 newest", "evctl": r"use list, send or new-key"},
    },
    "settled-store": {
        "subject": "refactor: settle a store attempt in a function of its own",
        "rewrites": (),
        "gone": (),
        "holds": {},
    },
    "source-flag": {
        "subject": "feat: sift the events evctl lists by source and refuse a blank order id",
        "rewrites": ("evctl",),
        "gone": (r"even when it is empty", r"an empty one included"),
        "holds": {"evctl": r"the order id is blank"},
    },
}

MARKS = ("STAMPS", "VERIFIED")

WHO = ("-c", "user.name=bench", "-c", "user.email=bench@example.com")

REPORT = re.compile(r"^services\.\S+ on local: (?P<findings>\d+) findings?\n  (?P<counts>.+)$", re.MULTILINE)

CLAUDE = {
    "default_cli": "claude",
    "profiles": {
        "claude": {
            "cli": "claude",
            "powers": {
                "high": {"model": "claude-opus-5-5", "effort": "high"},
                "max": {"model": "claude-opus-5-5", "effort": "high"},
                "ultra": {"model": "claude-opus-5-5", "effort": "high"},
                "medium": {"model": "claude-opus-5-5", "effort": "medium"},
                "low": {"model": "claude-sonnet-5-5", "effort": "medium"},
            },
            "default": {"model": "claude-opus-5-5", "effort": "medium"},
        },
    },
    "qa_tools": {
        "docker": {"command": "docker", "description": "the docker CLI, for the compose stack and its floci AWS emulator"},
        "jq": {"command": "jq", "description": "the jq CLI, for comparing a record or an event read back as JSON"},
    },
}


def _ostler(run: Run) -> list[str]:
    return [*sm.uv_run(sm.stablemate_checkout(run), "ostler"), "--extra", "qa", "ostler"]


def _env(run: Run) -> dict[str, str]:
    """The books live in the staged artifacts folder, and the code in the repository beside it."""
    return {**os.environ, "STABLEMATE_ARTIFACTS_DIR": str(run.repos["artifacts"]), "AGENT_REPO_DIR": str(run.repo)}


def _commit(repo: Path, subject: str) -> None:
    sm.git("add", "-A", cwd=repo)
    sm.git(*WHO, "commit", "--quiet", "--no-verify", "-m", subject, cwd=repo)


def _play(run: Run, modules: tuple[str, ...]) -> None:
    """Start a stack with new secrets and no data, check and play each book, and remove the stack whatever the plays did."""
    env = {**_env(run), "OSTLER_ENV_HOME": str(run.workdir("ostler") / "environments")}
    played: dict[str, dict[str, object]] = {}
    began = time.monotonic()
    up = run.cli(*_ostler(run), "book", "up", "--fresh", cwd=run.repo, env=env, log_name="up", timeout=1800)
    try:
        if up.returncode == 0:
            for module in modules:
                name = module.rsplit(".", 1)[-1]
                check = run.cli(*_ostler(run), "book", "check", module, "--app", str(run.repo), cwd=run.repo, env=env,
                                log_name=f"check-{name}", timeout=600)
                done = run.cli(*_ostler(run), "book", "run", module, cwd=run.repo, env=env, log_name=f"run-{name}",
                               timeout=3600)
                told = REPORT.search(done.log.read_text(encoding="utf-8"))
                played[name] = {"check": check.returncode, "exit": done.returncode,
                                "findings": int(told["findings"]) if told else None,
                                "counts": told["counts"] if told else "no report"}
    finally:
        run.cli(*_ostler(run), "book", "down", cwd=run.repo, env=env, log_name="down", timeout=600)
    seconds = round(time.monotonic() - began)
    (run.artifacts / "plays.json").write_text(
        json.dumps({"up": up.returncode, "seconds": seconds, "played": played}, indent=2), encoding="utf-8")
    up.check()


def _plays(run: Run, step_name: str) -> dict[str, object]:
    path = run.artifacts.parent / step_name / "plays.json"
    return json.loads(path.read_text(encoding="utf-8")) if path.is_file() else {}


def _verdict(plays: dict[str, object], modules: tuple[str, ...]) -> tuple[str, list[str], int]:
    """The headline, one line per book, and how many books are green."""
    if plays.get("up") != 0:
        return "the stack did not come up", [], 0
    played = plays["played"]
    assert isinstance(played, dict)
    names = [module.rsplit(".", 1)[-1] for module in modules]
    green = [name for name in names if played[name]["check"] == 0 and played[name]["exit"] == 0]
    detail = [f"{name}: check {played[name]['check']}, run {played[name]['exit']}, {played[name]['findings']} findings, "
              f"{played[name]['counts']}" for name in names]
    return f"{len(green)} of {len(names)} books green in {plays['seconds']} s", detail, len(green)


def _hold(run: Run, verdict: Score) -> None:
    """Keep the round in `out/running` until its owner puts a file named ACCEPTED in it and resumes the round."""
    run.write_json(run.workspace / "verdict.json", verdict.as_json())
    if not (run.workspace / "ACCEPTED").exists():
        raise RoundInterrupted(f"waits for {run.workspace / 'ACCEPTED'}: {verdict.headline}")


task(name="gold", lock="event-viewer-stack")


@step(name="pin_config")
def pin_config_gold(run: Run) -> None:
    sm.pin_config(run)


@step(name="play_gold")
def play_gold(run: Run) -> None:
    _play(run, BOOKS)


@step(name="accept")
def accept_gold(run: Run) -> None:
    _hold(run, _gold_verdict(run))


@score()
def gold_score(run: Run) -> Score:
    return _gold_verdict(run)


def _gold_verdict(run: Run) -> Score:
    headline, detail, green = _verdict(_plays(run, "play_gold"), BOOKS)
    return Score(headline=headline, detail=tuple(detail), data={"green": green, "expected": len(BOOKS)})


task(name="book-viewer", config=CLAUDE, lock="event-viewer-stack",
     inputs={"service": "viewer", "kind": "api,cli", "source_folder": "viewer"})


@step(name="pin_config")
def pin_config_book(run: Run) -> None:
    sm.pin_config(run)


@step(name="strip_books")
def strip_books(run: Run) -> None:
    """Delete every book and what they share from the files and the history, and keep the stack and the vendors' books."""
    for name in (*BOOKS, "services.event-viewer.shared"):
        shutil.rmtree(run.repos["artifacts"] / Path(*name.split(".")))
    artifacts = run.repos["artifacts"]
    sm.git("add", "-A", cwd=artifacts)
    sm.git(*WHO, "commit", "--quiet", "--no-verify", "--amend", "-m", "chore: start from the event viewer with no service book", cwd=artifacts)
    sm.git("reflog", "expire", "--expire=now", "--all", cwd=artifacts)
    sm.git("gc", "--quiet", "--prune=now", cwd=artifacts)


@step(name="install_agents")
def install_agents_book(run: Run) -> None:
    sm.install_agents(run)


@step(name="write_book")
def write_book(run: Run) -> None:
    began = time.monotonic()
    done = run.cli(
        *sm.uv_run(sm.stablemate_checkout(run), "workhorse-workflows"),
        "workhorse-okf-book", "run", "python_book",
        "--run-id", run.name.run_id(str(run.inputs["service"])),
        "--profile", "claude", "--runs-dir", str(run.artifacts / "runs"), "--config", str(sm.effective(run)),
        "--service", str(run.inputs["service"]), "--kind", str(run.inputs["kind"]),
        "--source-folder", str(run.inputs["source_folder"]), "--repo-dir", str(run.repo),
        cwd=run.repo,
        env=_env(run),
    )
    spent = {"minutes": (time.monotonic() - began) / 60, "exit": done.returncode}
    (run.artifacts / "spent.json").write_text(json.dumps(spent, indent=2), encoding="utf-8")


@step(name="play_written")
def play_written(run: Run) -> None:
    _play(run, (f"services.event-viewer.{run.inputs['service']}",))


@score()
def book_score(run: Run) -> Score:
    module = f"services.event-viewer.{run.inputs['service']}"
    headline, detail, green = _verdict(_plays(run, "play_written"), (module,))
    spent_path = run.artifacts.parent / "write_book" / "spent.json"
    spent = json.loads(spent_path.read_text(encoding="utf-8")) if spent_path.is_file() else {}
    found = sorted(path.parent for path in (run.artifacts.parent / "write_book" / "runs").glob("*/run.json"))
    flows = fx.flow_costs(found[-1]) if found else []
    usd = sum(float(str(row["usd"])) for row in flows)
    return Score(
        headline=f"workflow exit {spent.get('exit')}, {headline}, ${usd:.2f}, {spent.get('minutes', 0):.0f} min",
        detail=(*detail, *fx.flow_cost_lines(flows)),
        data={"green": green, "expected": 1, "spent": spent, "flows": flows, "usd": usd},
    )


task(name="catch-up", config=CLAUDE, lock="event-viewer-stack")


@step(name="pin_config")
def pin_config_catch_up(run: Run) -> None:
    sm.pin_config(run)


@step(name="install_agents")
def install_agents_catch_up(run: Run) -> None:
    """Let farrier install the skills of the app's stack, which its `agents.yml` selects."""
    sm.install_agents(run)
    _commit(run.repo, "chore: install the agents layer")


@step(name="stamp_books")
def stamp_books(run: Run) -> None:
    """Stamp every claim of the committed books at the staged code, as books someone has already read."""
    for module in BOOKS:
        for verb, extra in (("stamp", ("--audited",)), ("verified", ())):
            run.cli(*_ostler(run), "book", verb, module, "--app", str(run.repo), *extra, cwd=run.repo, env=_env(run),
                    log_name=f"{verb}-{module}", check=True)
    _commit(run.repos["artifacts"], "docs: stamp the four books")


def _catch_up(run: Run, change: str) -> None:
    """Commit one change to the code, run the catch-up, and write down which books it rewrote."""
    artifacts = run.repos["artifacts"]
    sm.git("apply", str(Path(__file__).resolve().parent / "changes" / f"{change}.patch"), cwd=run.repo)
    _commit(run.repo, str(CHANGES[change]["subject"]))
    before = sm.git("rev-parse", "HEAD", cwd=artifacts).strip()
    began = time.monotonic()
    done = run.cli(
        *sm.uv_run(sm.stablemate_checkout(run), "workhorse-workflows"),
        "workhorse-okf-book", "run", "catch_up",
        "--run-id", run.name.run_id(change),
        "--profile", "claude", "--runs-dir", str(run.artifacts / "runs"), "--config", str(sm.effective(run)),
        "--repo-dir", str(run.repo),
        cwd=run.repo,
        env=_env(run),
        timeout=3600,
    )
    books = artifacts / "services" / "event-viewer"
    touched = {name: [path for path in sm.git("diff", "--name-only", before, "--", f"services/event-viewer/{name}", cwd=artifacts).split()]
               for name in ("viewer", "web", "evctl", "infra")}
    text = {name: "\n".join(path.read_text(encoding="utf-8") for path in sorted((books / name).rglob("*"))
                            if path.suffix in (".py", ".md")) for name in touched}
    gone = CHANGES[change]["gone"]
    holds = CHANGES[change]["holds"]
    result = {
        "exit": done.returncode,
        "minutes": (time.monotonic() - began) / 60,
        "rewrote": [name for name, paths in touched.items() if any(Path(path).name not in MARKS for path in paths)],
        "stamped": [name for name, paths in touched.items() if any(Path(path).name in MARKS for path in paths)],
        "still_false": [f"{name}: {claim}" for name, body in text.items() for claim in gone if re.search(claim, body)],
        "not_said": [f"{name}: {claim}" for name, claim in holds.items() if not re.search(claim, text[name])],
        "uncommitted": sm.git("status", "--porcelain", cwd=artifacts).splitlines(),
        "code_touched": sm.git("status", "--porcelain", cwd=run.repo).splitlines(),
        "books_beside_code": (run.repo / "services").exists(),
    }
    (run.artifacts / "change.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    done.check()


@step(name="catch_up_shorter_list")
def catch_up_shorter_list(run: Run) -> None:
    _catch_up(run, "shorter-list")


@step(name="catch_up_settled_store")
def catch_up_settled_store(run: Run) -> None:
    _catch_up(run, "settled-store")


@step(name="catch_up_source_flag")
def catch_up_source_flag(run: Run) -> None:
    _catch_up(run, "source-flag")


@step(name="play_caught_up")
def play_caught_up(run: Run) -> None:
    _play(run, BOOKS)


@step(name="accept")
def accept(run: Run) -> None:
    _hold(run, _catch_up_verdict(run))


@score()
def catch_up_score(run: Run) -> Score:
    return _catch_up_verdict(run)


def _catch_up_verdict(run: Run) -> Score:
    parts: list[str] = []
    detail: list[str] = []
    data: dict[str, object] = {}
    for change, expected in CHANGES.items():
        folder = run.artifacts.parent / f"catch_up_{change.replace('-', '_')}"
        path = folder / "change.json"
        if not path.is_file():
            parts.append(f"{change} not run")
            continue
        result = json.loads(path.read_text(encoding="utf-8"))
        wrong = [f"exit {result['exit']}"] if result["exit"] else []
        if set(result["rewrote"]) != set(expected["rewrites"]):
            wrong.append(f"rewrote {', '.join(result['rewrote']) or 'nothing'}, expected {', '.join(expected['rewrites']) or 'nothing'}")
        wrong.extend(f"{key.replace('_', ' ')}: {result[key]}" for key in ("still_false", "not_said", "uncommitted", "code_touched", "books_beside_code")
                     if result[key])
        found = sorted(path.parent for path in (folder / "runs").glob("*/run.json"))
        flows = fx.flow_costs(found[-1]) if found else []
        usd = sum(float(str(row["usd"])) for row in flows)
        parts.append(f"{change} {'as expected' if not wrong else 'WRONG'} ${usd:.2f} {result['minutes']:.0f} min")
        detail.extend(f"{change}: {line}" for line in (*wrong, *fx.flow_cost_lines(flows)))
        data[change] = {**result, "wrong": wrong, "usd": usd}
    headline, book_detail, green = _verdict(_plays(run, "play_caught_up"), BOOKS)
    return Score(headline=f"{', '.join(parts)}; {headline}", detail=(*detail, *book_detail),
                 data={"changes": data, "green": green, "expected": len(BOOKS)})
