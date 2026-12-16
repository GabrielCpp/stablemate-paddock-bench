"""event-viewer: does a book prove the outside services an app leans on, through the stand-in?

The data is the event viewer, four services in one repository, each with a book of its own. `viewer` is one
Go program: it serves the API that lists the newest events, and handles the queue that EventBridge feeds.
`web` is the SvelteKit page over it. `evctl` is the command-line tool that lists and sends events. `infra` is
the terraform that deploys them, on floci locally. Sign-in goes through zeroauthy and the LaunchDarkly flag
`show-event-detail` hides a column. The committed books are the answer key, one set of dependencies each.

`gold` plays the committed books on the local stack and scores what each dependency line says. It is the
baseline a written book is held against, and the check that the stack still comes up.
`book-viewer` deletes every book, has the okf-book workflow write the viewer's book from the code, then plays
it the same way. Its headline lists each dependency the written book proves next to the gold one.
"""

from __future__ import annotations

import json
import re
import shutil
import time
from pathlib import Path

from paddock import Run, Score, score, step, task
from paddock.tasks import forensics as fx
from paddock.tasks import stablemate as sm

GOLD = {
    "services.viewer": ("flag show-event-detail", "service sign-in", "event stream company-bus"),
    "services.web": ("flag show-event-detail", "service sign-in"),
    "services.evctl": ("service sign-in", "event stream company-bus"),
    "services.infra": (),
}

LINE = re.compile(r"^(flag|service|event stream) (\S+): (.+)$")

CLAUDE = {
    "default_cli": "claude",
    "profiles": {
        "claude": {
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


def _install_boto3(run: Run) -> None:
    """Install the AWS client beside ostler, as its user does, because ostler ships no cloud SDK."""
    checkout = sm.stablemate_checkout(run)
    run.cli(*_ostler(run), "--help", cwd=run.repo, log_name="ostler-venv", timeout=600, check=True)
    run.cli("uv", "pip", "install", "--python", str(checkout / ".venv"), "boto3", cwd=run.repo, log_name="boto3",
            timeout=600, check=True)


def _play(run: Run, modules: tuple[str, ...]) -> None:
    """Bring the stack up, play each book, and take the stack down whatever the plays did."""
    env = sm.trial_env(run.repo)
    played: dict[str, dict[str, object]] = {}
    _install_boto3(run)
    up = run.cli(*_ostler(run), "env", "up", cwd=run.repo, env=env, log_name="env-up", timeout=1800)
    try:
        if up.returncode == 0:
            for module in modules:
                done = run.cli(*_ostler(run), "book", "run", module, "--out", str(run.workdir(f"play-{module}")),
                               cwd=run.repo, env=env, log_name=f"run-{module}", timeout=3600)
                played[module] = {"exit": done.returncode, "lines": _dependency_lines(done.log.read_text(encoding="utf-8"))}
    finally:
        run.cli(*_ostler(run), "env", "down", cwd=run.repo, env=env, log_name="env-down", timeout=600)
    (run.artifacts / "plays.json").write_text(json.dumps({"env_up": up.returncode, "played": played}, indent=2), encoding="utf-8")
    up.check()


def _dependency_lines(output: str) -> dict[str, str]:
    found: dict[str, str] = {}
    for line in output.splitlines():
        matched = LINE.match(line.strip())
        if matched:
            found[f"{matched[1]} {matched[2]}"] = matched[3]
    return found


def _plays(run: Run, step_name: str) -> dict[str, object]:
    path = run.artifacts.parent / step_name / "plays.json"
    return json.loads(path.read_text(encoding="utf-8")) if path.is_file() else {}


def _against_gold(plays: dict[str, object], modules: tuple[str, ...]) -> tuple[str, list[str], int, int]:
    if plays.get("env_up") != 0:
        return "the stack did not come up", [], 0, sum(len(GOLD[module]) for module in modules)
    played = plays.get("played") or {}
    detail: list[str] = []
    proven = expected = 0
    parts: list[str] = []
    for module in modules:
        result = played.get(module, {}) if isinstance(played, dict) else {}
        lines = result.get("lines", {}) if isinstance(result, dict) else {}
        hits = [name for name in GOLD[module] if str(lines.get(name, "")).startswith("proven")]
        proven += len(hits)
        expected += len(GOLD[module])
        parts.append(f"{module.rsplit('.', 1)[-1]} run {result.get('exit', 'none') if isinstance(result, dict) else 'none'}, "
                     f"{len(hits)}/{len(GOLD[module])} dependencies proven")
        detail.extend(f"{module}: {name}: {lines.get(name, 'not stated')}" for name in GOLD[module])
        detail.extend(f"{module}: {name}: {said} (not in gold)" for name, said in lines.items() if name not in GOLD[module])
    return ", ".join(parts), detail, proven, expected


task(name="gold", lock="event-viewer-stack")


@step(name="pin_config")
def pin_config_gold(run: Run) -> None:
    sm.pin_config(run)


@step(name="play_gold")
def play_gold(run: Run) -> None:
    _play(run, tuple(GOLD))


@score()
def gold_score(run: Run) -> Score:
    headline, detail, proven, expected = _against_gold(_plays(run, "play_gold"), tuple(GOLD))
    return Score(headline=headline, detail=tuple(detail), data={"proven": proven, "expected": expected})


task(name="book-viewer", config=CLAUDE, lock="event-viewer-stack",
     inputs={"service": "viewer", "kind": "api,cli", "source_folder": "viewer"})


@step(name="pin_config")
def pin_config_book(run: Run) -> None:
    sm.pin_config(run)


@step(name="strip_books")
def strip_books(run: Run) -> None:
    """Delete every book and what they share, and keep the stack, so the workflow writes from the code alone."""
    for name in (*GOLD, "services.shared"):
        shutil.rmtree(run.repo / Path(*name.split(".")))
    sm.git("add", "-A", "--", "services", cwd=run.repo)
    sm.git("-c", "user.name=bench", "-c", "user.email=bench@example.com", "commit", "--quiet", "--no-verify",
           "-m", "chore: start from the event viewer with no service book", cwd=run.repo)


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
        "--params", json.dumps({"service": run.inputs["service"], "kind": run.inputs["kind"],
                                "source_folder": run.inputs["source_folder"], "repo_dir": str(run.repo)}),
        cwd=run.repo,
        env={**sm.trial_env(run.repo), "AGENT_REPO_DIR": str(run.repo)},
    )
    spent = {"minutes": (time.monotonic() - began) / 60, "exit": done.returncode}
    (run.artifacts / "spent.json").write_text(json.dumps(spent, indent=2), encoding="utf-8")


@step(name="play_written")
def play_written(run: Run) -> None:
    module = f"services.{run.inputs['service']}"
    check = run.cli(*_ostler(run), "book", "check", module, "--app", str(run.repo), cwd=run.repo,
                    env=sm.trial_env(run.repo), log_name="check")
    (run.artifacts / "check.json").write_text(json.dumps({"exit": check.returncode}), encoding="utf-8")
    _play(run, (module,))


@score()
def book_score(run: Run) -> Score:
    module = f"services.{run.inputs['service']}"
    headline, detail, proven, expected = _against_gold(_plays(run, "play_written"), (module,))
    check_path = run.artifacts.parent / "play_written" / "check.json"
    check = json.loads(check_path.read_text(encoding="utf-8")).get("exit") if check_path.is_file() else None
    spent_path = run.artifacts.parent / "write_book" / "spent.json"
    spent = json.loads(spent_path.read_text(encoding="utf-8")) if spent_path.is_file() else {}
    found = sorted(path.parent for path in (run.artifacts.parent / "write_book" / "runs").glob("*/run.json"))
    flows = fx.flow_costs(found[-1]) if found else []
    usd = sum(float(str(row["usd"])) for row in flows)
    return Score(
        headline=f"workflow exit {spent.get('exit')}, check {check}, {headline}, ${usd:.2f}, {spent.get('minutes', 0):.0f} min",
        detail=(*detail, *fx.flow_cost_lines(flows)),
        data={"proven": proven, "expected": expected, "check_exit": check, "spent": spent, "flows": flows, "usd": usd},
    )
