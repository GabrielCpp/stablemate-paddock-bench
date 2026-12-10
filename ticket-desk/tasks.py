"""ticket-desk — the work-shaped fixture: a Svelte web monorepo, a Flutter app and a Go gRPC backend on DynamoDB."""

from __future__ import annotations

import json
import shutil
import subprocess
import time
from pathlib import Path

from paddock import Run, Score, score, step, task
from paddock.tasks import forensics as fx
from paddock.tasks import stablemate as sm
from paddock.tasks import tree

APP_URL = "http://localhost:5173/"

REPOS = {
    "customer-ui": "gamma",
    "it-portal": "gamma",
    **dict.fromkeys(
        ("mobile-gateway", "shared", "ticket", "user", "notifications", "asset", "sla", "knowledge", "attachment", "audit", "reporting"),
        "zeta",
    ),
}

CLAUDE = {
    "default_cli": "claude",
    "profiles": {
        "claude": {
            "powers": {
                "high": {"model": "opus", "effort": "high"},
                "max": {"model": "opus", "effort": "high"},
                "ultra": {"model": "opus", "effort": "high"},
                "medium": {"model": "opus", "effort": "medium"},
                "low": {"model": "sonnet", "effort": "medium"},
            },
            "default": {"model": "opus", "effort": "medium"},
        },
    },
    "qa_tools": {
        "docker": {"command": "docker", "description": "the docker CLI, for the compose stack and its Floci AWS emulator"},
        "grpcurl": {"command": "grpcurl", "description": "grpcurl, for calling a zeta service directly as a read-back"},
        "jq": {"command": "jq", "description": "the jq CLI, for comparing a record or an event read back as JSON"},
    },
}

CODEX = {
    "default_cli": "codex",
    "profiles": {
        "codex": {
            "powers": {
                "high": {"model": "@gpt-6.2-astra", "effort": "high"},
                "max": {"model": "@gpt-6.2-astra", "effort": "high"},
                "ultra": {"model": "@gpt-6.2-astra", "effort": "high"},
                "medium": {"model": "@gpt-6.2-astra", "effort": "medium"},
                "low": {"model": "@gpt-6.2-sol", "effort": "medium"},
            },
            "default": {"model": "@gpt-6.2-astra", "effort": "medium"},
        },
    },
    "qa_tools": CLAUDE["qa_tools"],
}

for _name in ("book", "operate", "catch", "story", "kill", "canary"):
    task(name=_name, config=CLAUDE)

    @step(name="pin_config")
    def pin_config(run: Run) -> None:
        sm.pin_config(run)

    if _name == "book":

        @step(name="install_agents")
        def install_agents(run: Run) -> None:
            sm.install_agents(run)


def _book(run: Run) -> list[str]:
    return [*sm.uv_run(sm.stablemate_checkout(run), "ostler"), "ostler", "book"]


def _kinds(index: Path) -> dict[str, int]:
    counts: dict[str, int] = {}
    if index.is_file():
        for line in index.read_text(encoding="utf-8").splitlines():
            kind = line.split("\t", 1)[0]
            counts[kind] = counts.get(kind, 0) + 1
    return counts


def _read(run: Run, step_name: str, file_name: str) -> dict[str, object]:
    path = run.artifacts.parent / step_name / file_name
    return json.loads(path.read_text(encoding="utf-8")) if path.is_file() else {}


def _stack_answers(run: Run) -> None:
    """The fixture's stack is started by hand from the gold checkout, on its fixed ports."""
    run.cli("curl", "-s", "-o", "/dev/null", "--max-time", "10", APP_URL, cwd=run.stage, check=True)
    run.cli("curl", "-s", "-o", "/dev/null", "--max-time", "10", "http://localhost:9000/.well-known/openid-configuration", cwd=run.stage, check=True)


def _strip_markdown_book(run: Run) -> None:
    artifacts = run.repos["artifacts"]
    shutil.rmtree(artifacts / "docs" / "services")
    sm.git("add", "-A", "--", "docs/services", cwd=artifacts)
    if run.inputs.get("owners"):
        for book in sorted((Path(__file__).parent / "books" / "services").glob("*/*")):
            if book.name != str(run.inputs["service"]):
                shutil.copytree(book, artifacts / "services" / REPOS[book.name] / book.name, ignore=shutil.ignore_patterns("__pycache__", "results"))
        sm.git("add", "-A", "--", "services", cwd=artifacts)
    who = ("-c", "user.name=bench", "-c", "user.email=bench@example.com")
    tree_id = subprocess.run(["git", "write-tree"], cwd=artifacts, check=True, capture_output=True, text=True).stdout.strip()
    commit = subprocess.run(["git", *who, "commit-tree", tree_id, "-m", "chore: start from the artifacts with no service book"],
                            cwd=artifacts, check=True, capture_output=True, text=True).stdout.strip()
    subprocess.run(["git", "reset", "-q", "--hard", commit], cwd=artifacts, check=True)
    for remote in subprocess.run(["git", "remote"], cwd=artifacts, check=True, capture_output=True, text=True).stdout.split():
        subprocess.run(["git", "remote", "remove", remote], cwd=artifacts, check=True)
    for ref in subprocess.run(["git", "for-each-ref", "--format=%(refname)"], cwd=artifacts, check=True, capture_output=True, text=True).stdout.split():
        if ref != subprocess.run(["git", "symbolic-ref", "HEAD"], cwd=artifacts, check=True, capture_output=True, text=True).stdout.strip():
            subprocess.run(["git", "update-ref", "-d", ref], cwd=artifacts, check=True)
    subprocess.run(["git", "reflog", "expire", "--expire=now", "--all"], cwd=artifacts, check=True)
    subprocess.run(["git", "gc", "-q", "--prune=now"], cwd=artifacts, check=True)


def _reseed() -> None:
    stack = Path(__file__).resolve().parent / "data" / "zeta"
    subprocess.run(["make", "down"], cwd=stack, check=True, capture_output=True, text=True)
    failures: list[str] = []
    for _ in range(5):
        started = subprocess.run(["make", "up"], cwd=stack, capture_output=True, text=True)
        if started.returncode == 0:
            break
        failures.append((started.stdout + started.stderr)[-2000:])
        time.sleep(10)
    else:
        raise RuntimeError("make up failed five times:\n" + "\n---\n".join(failures))
    subprocess.run(["make", "seed"], cwd=stack, check=True, capture_output=True, text=True)
    subprocess.run(["curl", "-s", "-o", "/dev/null", "--retry", "40", "--retry-delay", "3", "--retry-connrefused",
                    "http://localhost:9000/.well-known/openid-configuration"], check=True)


def _write_book(run: Run) -> None:
    _reseed()
    started = tree.launch(run, run.stage)
    code = run.repos[str(run.inputs["repo"])]
    service = str(run.inputs["service"])
    profile = str(run.inputs.get("profile") or "claude")
    runs_dir = ("--runs-dir", str(run.artifacts / "runs")) if "profile" in run.inputs else ()
    began = time.monotonic()
    done = run.cli(
        *sm.uv_run(sm.stablemate_checkout(run), "workhorse-workflows"),
        "workhorse-okf-book", "run", "python_book",
        "--run-id", run.name.run_id(service, *(("owned",) if run.inputs.get("owners") else ())),
        "--profile", profile, *runs_dir, "--config", str(started.config),
        "--params", json.dumps({"service": service, "kind": run.inputs["kind"], "source_folder": run.inputs["source_folder"], "repo_dir": str(code)}),
        cwd=code,
        env={**started.env, "AGENT_REPO_DIR": str(code)},
    )
    dollars = 0.0
    turns = 0
    for metrics in code.glob(".agents/runs/**/metrics.jsonl"):
        before: dict[str, float] = {}
        for line in metrics.read_text(encoding="utf-8").splitlines():
            if line.strip():
                record = json.loads(line)
                node, now = str(record.get("node")), float(record.get("dollars") or 0)
                dollars += now - before.get(node, 0.0) if now >= before.get(node, 0.0) else now
                before[node] = now
                turns += 1
    spent = {"dollars": dollars, "minutes": (time.monotonic() - began) / 60, "turns": turns, "exit": done.returncode}
    (run.artifacts / "spent.json").write_text(json.dumps(spent, indent=2), encoding="utf-8")


def _judge(run: Run) -> None:
    started = tree.launch(run, run.stage)
    code, artifacts = run.repos[str(run.inputs["repo"])], run.repos["artifacts"]
    service = str(run.inputs["service"])
    module = f"services.{run.inputs['repo']}.{service}"
    out = run.workdir("judge")
    check = run.cli(*_book(run), "check", module, "--app", str(code), cwd=artifacts, env=started.env)
    missing = run.cli(*_book(run), "missing", module, "--app", str(code), "--under", str(run.inputs["source_folder"]), cwd=artifacts, env=started.env)
    plays = []
    for number in (1, 2, 3):
        _reseed()
        plays.append(run.cli(*_book(run), "run", module, "--out", str(out / f"play-{number}"), cwd=artifacts, env=started.env))
    exits = [played.returncode for played in plays]
    judged = {
        "check_exit": check.returncode,
        "missing_exit": missing.returncode,
        "run_exit": next((code for code in exits if code), 0),
        "run_exits": exits,
        "kinds": _kinds(artifacts / "services" / str(run.inputs["repo"]) / service / "index.tsv"),
        "code_touched": sm.git("status", "--porcelain", cwd=code).strip(),
    }
    (run.artifacts / "judgement.json").write_text(json.dumps(judged, indent=2, sort_keys=True), encoding="utf-8")


def _flow_score(run: Run) -> Score:
    judged = _read(run, "judge_book", "judgement.json")
    spent = _read(run, "write_book", "spent.json")
    gates = {name: judged.get(f"{name}_exit") for name in ("check", "missing", "run")}
    cost = f"${spent['dollars']:.2f}, {spent['minutes']:.0f} min" if spent else "no model cost"
    flows: list[dict[str, object]] = []
    share: dict[str, object] | None = None
    lines: list[str] = []
    if "profile" in run.inputs:
        found = sorted(path.parent for path in (run.artifacts.parent / "write_book" / "runs").glob("*/run.json"))
        if found:
            flows = fx.flow_costs(found[-1])
            share = fx.quota_share(found[-1])
            lines = [*fx.flow_cost_lines(flows), *([fx.quota_line(share)] if share is not None else [])]
        usd = sum(float(str(row["usd"])) for row in flows)
        cost = f"${usd:.2f}, {spent.get('minutes', 0):.0f} min" if found else "cost: the launch left no run dir"
    kinds = judged.get("kinds") or {}
    listed = ", ".join(f"{count} {kind}" for kind, count in sorted(kinds.items())) or "no index"
    exits = judged.get("run_exits") or []
    if len(set(exits)) > 1:
        lines.append(f"play exits differ: {', '.join(str(code) for code in exits)}")
    return Score(
        headline=f"check {gates['check']}, missing {gates['missing']}, run {gates['run']}, {listed}, {cost}",
        detail=tuple(lines),
        data={"judged": judged, "spent": spent, "flows": flows, "quota": share},
    )


BOOKS = {
    "book-flow": ("customer-ui", "web", REPOS["customer-ui"], "apps/customer-ui"),
    "book-flow-it-portal": ("it-portal", "web", REPOS["it-portal"], "apps/it-portal"),
    "book-flow-mobile-gateway": ("mobile-gateway", "http", REPOS["mobile-gateway"], "mobile-gateway"),
    **{f"book-flow-{name}": (name, "grpc", REPOS[name], name)
       for name in ("ticket", "user", "notifications", "asset", "sla", "knowledge", "attachment", "audit", "reporting")},
}

PAIRS = {f"{name}-{profile}": (*BOOKS[name], profile, config)
         for name in ("book-flow", "book-flow-ticket")
         for profile, config in (("claude", CLAUDE), ("codex", CODEX))}

OWNED = {"book-flow-mobile-gateway-owned": ("mobile-gateway", "http", REPOS["mobile-gateway"], "mobile-gateway")}

FLOWS = {**{name: (*row, None, CLAUDE) for name, row in {**BOOKS, **OWNED}.items()}, **PAIRS}

for _task, (_service, _kind, _repo, _folder, _profile, _config) in FLOWS.items():
    task(name=_task, config=_config, lock="ticket-desk-stack",
         inputs={"service": _service, "kind": _kind, "repo": _repo, "source_folder": _folder, "owners": _task in OWNED,
                 **({"profile": _profile} if _profile else {})})

    @step(name="pin_config")
    def pin_config_flow(run: Run) -> None:
        sm.pin_config(run)

    @step(name="install_agents")
    def install_agents_flow(run: Run) -> None:
        sm.install_agents(run)

    @step(name="app_answers")
    def app_answers(run: Run) -> None:
        _stack_answers(run)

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
