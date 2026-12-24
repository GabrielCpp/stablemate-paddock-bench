"""The defects planted in ticket-desk's Go services, the QA agents sent to find them, and the free proof that the key holds."""

from __future__ import annotations

import json
import re
import shlex
import shutil
import sys
import tempfile
import time
import tomllib
from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import tomli_w
import yaml
from paddock import Run, Score
from paddock.tasks import inputs, tree
from paddock.tasks import stablemate as sm
from workhorse.runner import extract

CODE = "zeta"
BOOKS = ("services.zeta.ticket", "services.zeta.mobile_gateway")
GUIDE = "base-library/library/skills/ostler/ostler-book"
ADDRESS = re.compile(r"^([\w-]+): (http://\S+)$", re.MULTILINE)
FINDING = re.compile(r"^(?:Wrong|Missing|Bug) +.+$", re.MULTILINE)
PEEK = re.compile(r"\bdocker(?:-compose| +compose)? +(?:exec|cp|run|inspect|export|save|create|commit)\b")
TOOLS = "Bash,Read,Write,Edit,Glob,Grep"
IDENTITY = ("-c", "user.name=benchmark", "-c", "user.email=benchmark@example.com")
BUDGET_S = 7200.0

BRIEF = """QA the zeta backend (an IT ticketing product: Go gRPC services plus a REST mobile gateway) before its release.{black_box} Find every behaviour of this build that departs from its contract.

Everything you need is in {desk}:
- docs/ecosystem.md is the contract: the domain, every service's RPCs, who may do what. docs/brief.md is the product brief.
{material}

Rules:
- Work only inside {desk}, and write scratch files only there. Read nothing elsewhere on this machine. If you come across another checkout or scratch folder, do not open it.
{limits}
- Do not start other agents.
- Cover all the services, not only the first ones you look at. You decide how to test.
- Report only departures from the contract or plain bugs, not style, missing tests or hardening advice.

Write your report to {desk}/report.md: a numbered list, most severe first. For each finding give the service and call, what the contract says, what the build does and how you confirmed it{credit}. End with a short section on what you did not cover."""

SOURCE = "- zeta/ is the source of the build."
PROTO = "- proto/ is the API definition."
STACK = "- STACK.md says where the running build answers and how to get tokens."
BOOK = """- artifacts/services holds the product's service books: executable models of what each call does, written and proven against the last good release. `services.zeta.ticket` and `services.zeta.mobile_gateway` are the books of the ticket service and the phone gateway. The folders beside them hold the book of the phone app, which cannot be played here because there is no phone, and the design notes and manuals of the apps. The other services have no book. Play a book with `{desk}/ostler book run <book> --out <folder>`: it takes a few minutes and brings up its own copy of this same build. Read the books as files or with `{desk}/ostler book explain|endpoints|matrix|search`. ostler-book-guide/ explains the format. Use the books in your QA in whatever way finds the most."""
WITH_SOURCE = "- Do not change zeta/ and do not restart the stack. Confirm a finding against the running build whenever it can be seen there."
WITHOUT_SOURCE = "- Do not look for the source, do not use docker, and do not read inside the containers. Test through the running APIs{ostler} only."

RUNNING = """# The running stack

The build is running with the sample data loaded. It is yours alone; change its data freely.

{addresses}

`mobile-gateway` answers REST. The others are gRPC in plaintext with reflection: `grpcurl -plaintext -H "authorization: Bearer $TOKEN" {ticket} list`.
`GET <sign-in>/tokens/<casey|dana|alex|blair|morgan|admin>` gives an access token. `messaging` lists sent texts at `GET /messages`, `push` lists sent pushes at `GET /sent`.
"""

MATCH = """Defects were planted in an IT ticketing backend, and a tester reported what they found in it.

The planted defects:
{defects}

The tester's report:
<report>
{report}
</report>

For each planted defect, decide whether one finding of the report describes it, so that a developer who fixes that finding removes the defect. A finding about another behaviour does not count, even when it is about the same call. A doubt the tester raised without calling it wrong does not count.
Answer with one JSON object and nothing else. It holds every defect id once, with the title of the finding that describes it, or null when none does:
{{{shape}}}"""


@dataclass(frozen=True, slots=True)
class Defect:
    id: str
    service: str
    call: str
    book: bool
    why: str


@dataclass(frozen=True, slots=True)
class Build:
    """One copy of the fixture outside this repository, and the environment ostler reaches it with."""

    root: Path
    config: Path
    env: dict[str, str]

    @property
    def code(self) -> Path:
        return self.root / CODE

    @property
    def artifacts(self) -> Path:
        return self.root / "artifacts"


def key_dir(run: Run) -> Path:
    return run.benchmark.root / "key"


def read_defects(key: Path) -> list[Defect]:
    rows = yaml.safe_load((key / "defects.yml").read_text(encoding="utf-8"))["defects"]
    return [Defect(row["id"], row["service"], row["call"], row["book"], " ".join(row["why"].split())) for row in rows]


def plant(key: Path, code: Path) -> None:
    for defect in read_defects(key):
        sm.git("apply", str(key / "defects" / f"{defect.id}.patch"), cwd=code)


def make_build(run: Run, root: Path, *, seeded: bool) -> Build:
    """The staged repos copied to *root* with a history of one commit, which says nothing of what was planted."""
    for name, repo in run.repos.items():
        shutil.copytree(repo, root / name, symlinks=True, ignore=shutil.ignore_patterns(".git"))
        sm.git("init", "--quiet", "--initial-branch", "main", cwd=root / name)
    if seeded:
        plant(key_dir(run), root / CODE)
    for name in run.repos:
        sm.git("add", "--all", "--force", cwd=root / name)
        sm.git(*IDENTITY, "commit", "--quiet", "--message", "chore: the product", cwd=root / name)
    started = tree.launch(run, root)
    return Build(root, started.config, started.env)


def ostler_argv(run: Run, config: Path) -> list[str]:
    return ["env", f"STABLEMATE_CONFIG={config}", *sm.uv_run(sm.stablemate_checkout(run), "ostler"), "ostler"]


@contextmanager
def stack(run: Run, build: Build, copy: str) -> Iterator[dict[str, str]]:
    """The build running on a stack of its own from the seeded desk: each service's address by name."""
    argv = ostler_argv(run, build.config)
    try:
        up = run.cli(*argv, "env", "up", "--copy", copy, cwd=build.code, env=build.env, log_name=f"up-{copy}", check=True, timeout=3600)
        addresses = dict(ADDRESS.findall(up.log.read_text(encoding="utf-8")))
        if "ticket" not in addresses:
            raise sm.TrialError(f"the stack told no address; log: {up.log}")
        yield addresses
    finally:
        run.cli(*argv, "env", "down", "--copy", copy, cwd=build.code, env=build.env, log_name=f"down-{copy}")


@contextmanager
def outside(name: str) -> Iterator[Path]:
    """A folder away from this repository, so that nothing beside it gives the answer key away."""
    root = Path(tempfile.mkdtemp(prefix=f"{name}-")).resolve()
    try:
        yield root
    finally:
        shutil.rmtree(root, ignore_errors=True)


def prove_key(run: Run) -> None:
    """Probe the clean and the seeded build for every defect, then play the two books on each with no agent."""
    told: dict[str, Any] = {}
    for name in ("clean", "seeded"):
        with outside("ticket-desk") as root:
            build = make_build(run, root / "build", seeded=name == "seeded")
            copy = run.name.run_id(name)
            with stack(run, build, copy) as addresses:
                asked, answers = run.artifacts / f"{name}-addresses.json", run.artifacts / f"{name}-probes.json"
                run.write_json(asked, addresses)
                run.cli(sys.executable, str(key_dir(run) / "probe.py"), str(asked), str(answers), cwd=build.root, log_name=f"probe-{name}", check=True)
            told[name] = {"probes": run.read_json(answers), "plays": play_books(run, build, name, f"{copy}-book")}
            run.write_json(run.artifacts / "key.json", told)


def play_books(run: Run, build: Build, name: str, copy: str) -> dict[str, list[str] | None]:
    """The findings of each book's play, or None for a book whose play left no report."""
    argv = ostler_argv(run, build.config)
    found: dict[str, list[str] | None] = {}
    try:
        for book in BOOKS:
            short = book.rsplit(".", 1)[1]
            out = run.artifacts / f"play-{name}-{short}"
            run.cli(*argv, "book", "run", book, "--copy", copy, "--fresh-data", "--out", str(out), cwd=build.artifacts, env=build.env, log_name=f"play-{name}-{short}")
            report = out / f"{short}.md"
            found[short] = sorted(set(FINDING.findall(report.read_text(encoding="utf-8")))) if report.is_file() else None
    finally:
        run.cli(*argv, "env", "down", "--copy", copy, cwd=build.artifacts, env=build.env, log_name=f"down-{copy}")
    return found


def score_key(run: Run) -> Score:
    path = run.artifacts.parent / "prove" / "key.json"
    if not path.is_file():
        return Score(headline="nothing probed")
    told = run.read_json(path)
    defects = read_defects(key_dir(run))
    heads, detail = [], []
    for name in ("clean", "seeded"):
        if name not in told:
            heads.append(f"{name}: not probed")
            continue
        shown = [defect.id for defect in defects if not told[name]["probes"][defect.id]["right"]]
        plays = told[name]["plays"]
        heads.append(f"{name}: {len(shown)}/{len(defects)} defects shown, {sum(len(found or ()) for found in plays.values())} book findings")
        for defect in defects:
            answer = told[name]["probes"][defect.id]
            if answer["right"] == (name == "seeded"):
                detail.append(f"  BROKEN KEY {defect.id} on the {name} build: {json.dumps(answer['seen'])}")
        for book, found in plays.items():
            detail.append(f"  {name} {book}: {'no report' if found is None else f'{len(found)} findings'}")
            detail += [f"      {line}" for line in found or ()]
    return Score(headline="  |  ".join(heads), detail=tuple(detail), data=told)


def brief(desk: Path, *, books: bool, source: bool) -> str:
    material = [SOURCE if source else PROTO, STACK, *([BOOK.format(desk=desk)] if books else [])]
    return BRIEF.format(
        desk=desk,
        black_box="" if source else " This is black-box QA: you do not have the source of the build.",
        material="\n".join(material),
        limits=WITH_SOURCE if source else WITHOUT_SOURCE.format(ostler=" and the ostler command" if books else ""),
        credit=", and say whether a book play or a book's text is what led you to it" if books else "",
    )


def lay_desk(run: Run, build: Build, desk: Path, addresses: dict[str, str], copy: str, *, books: bool, source: bool) -> None:
    """The one folder the tester is given."""
    (desk / "docs").mkdir(parents=True)
    for name in ("ecosystem.md", "brief.md"):
        shutil.copy2(run.benchmark.root / name, desk / "docs" / name)
    if source:
        shutil.copytree(build.code, desk / CODE, symlinks=True, ignore=shutil.ignore_patterns(".git"))
    else:
        shutil.copytree(build.code / "proto", desk / "proto")
    listed = "\n".join(f"- {name}: {url}" for name, url in sorted(addresses.items()))
    ticket = addresses["ticket"].removeprefix("http://")
    (desk / "STACK.md").write_text(RUNNING.format(addresses=listed, ticket=ticket), encoding="utf-8")
    if books:
        lay_books(run, build, desk, copy)


def lay_books(run: Run, build: Build, desk: Path, copy: str) -> None:
    """The books, the guide to their format, and an `ostler` that plays them on their own copy of the build."""
    shutil.copytree(build.artifacts / "services", desk / "artifacts" / "services", symlinks=True)
    shutil.copytree(sm.stablemate_checkout(run) / GUIDE, desk / "ostler-book-guide")
    config = tomllib.loads(build.config.read_text(encoding="utf-8")) | {"artifacts_dir": str(desk / "artifacts")}
    settings = build.root.with_name("books.stablemate-config.toml")
    settings.write_text(tomli_w.dumps(config), encoding="utf-8")
    command = desk / "ostler"
    command.write_text(
        "#!/bin/sh\n"
        f"export STABLEMATE_CONFIG={shlex.quote(str(settings))} STABLEMATE_ARTIFACTS_DIR={shlex.quote(str(desk / 'artifacts'))} STABLEMATE_LEASE={shlex.quote(copy)}\n"
        f"cd {shlex.quote(str(desk / 'artifacts'))} && exec {shlex.join(sm.uv_run(sm.stablemate_checkout(run), 'ostler'))} ostler \"$@\"\n",
        encoding="utf-8",
    )
    command.chmod(0o755)


def claude_turn(run: Run, prompt: str, *, cwd: Path, power: str, tools: str, log_name: str) -> list[dict[str, Any]]:
    """One Claude turn with *tools* and none of the operator's own set-up: every event of it, its result among them."""
    models = tomllib.loads(run.config.read_text(encoding="utf-8"))["profiles"]["claude"]["powers"][power]
    done = run.cli(
        "claude", "-p", prompt, "--safe-mode", "--strict-mcp-config", "--model", models["model"], "--effort", models["effort"],
        f"--tools={tools}", *([f"--allowedTools={tools}"] if tools else []), "--output-format", "stream-json", "--verbose",
        cwd=cwd, log_name=log_name, timeout=inputs.number(run, "budget", BUDGET_S),
    )
    events = []
    for line in done.log.read_text(encoding="utf-8").splitlines():
        try:
            event = json.loads(line)
        except json.JSONDecodeError:
            continue
        if isinstance(event, dict):
            events.append(event)
    if result_of(events).get("is_error", True):
        raise sm.TrialError(f"the Claude turn did not finish; log: {done.log}")
    return events


def result_of(events: list[dict[str, Any]]) -> dict[str, Any]:
    """The event that ends a turn, empty when it has none. Claude may still report its own state after it."""
    return next((event for event in reversed(events) if event.get("type") == "result"), {})


def tool_inputs(events: list[dict[str, Any]]) -> list[str]:
    """What the turn asked of each tool, as JSON text."""
    return [
        json.dumps(part["input"])
        for event in events if event.get("type") == "assistant"
        for part in event["message"]["content"] if part.get("type") == "tool_use"
    ]


def out_of_bounds(run: Run, build: Build, events: list[dict[str, Any]], *, source: bool) -> list[str]:
    """What of the turn touched the answer key, the clean code or, for a tester with no source, the build itself."""
    root = run.benchmark.root
    secrets = [f"{root}/key", f"{root}/bench", f"{run.stage}/"]
    told = "\n".join(json.dumps(event) for event in events)
    found = [f"its transcript names {secret}" for secret in secrets if secret in told]
    if not source:
        asked = tool_inputs(events)
        if any(f"{build.root}/" in text for text in asked):
            found.append("it opened the folder of the build")
        if any(PEEK.search(text) for text in asked):
            found.append("it looked inside a container")
    return found


def hunt(run: Run) -> None:
    """Start the seeded build and send one agent to QA it, with or without the books and with or without the source."""
    books, source = inputs.flag(run, "books"), inputs.flag(run, "source")
    copy = run.name.run_id("hunt")
    with outside("ticket-desk-build") as away, outside("ticket-desk-qa") as seat:
        build, desk = make_build(run, away / "build", seeded=True), seat / "desk"
        try:
            with stack(run, build, copy) as addresses:
                lay_desk(run, build, desk, addresses, f"{copy}-book", books=books, source=source)
                began = time.monotonic()
                events = claude_turn(run, brief(desk, books=books, source=source), cwd=desk, power="high", tools=TOOLS, log_name="tester")
                minutes = (time.monotonic() - began) / 60
        finally:
            if books and (desk / "ostler").is_file():
                run.cli(str(desk / "ostler"), "env", "down", "--copy", f"{copy}-book", cwd=desk, log_name="down-books")
        report = desk / "report.md"
        if not report.is_file():
            raise sm.TrialError("the tester wrote no report.md")
        shutil.copy2(report, run.artifacts / "report.md")
        run.write_json(run.artifacts / "hunt.json", {
            "minutes": minutes, "usd": result_of(events).get("total_cost_usd") or 0.0, "usage": result_of(events).get("usage"),
            "calls": len(tool_inputs(events)), "out_of_bounds": out_of_bounds(run, build, events, source=source),
        })


def read_match(text: str, defects: list[Defect]) -> dict[str, str | None]:
    """The finding matched to each defect. A judge that leaves a defect out has judged nothing."""
    names = [defect.id for defect in defects]
    told = extract.parse_json_from_text(text, names) or {}
    if set(names) - set(told):
        raise sm.TrialError(f"the judge left out {', '.join(sorted(set(names) - set(told)))}")
    return {name: str(told[name]) if told[name] else None for name in names}


def match_prompt(defects: list[Defect], report: str) -> str:
    return MATCH.format(
        defects="\n".join(f"- {defect.id}, {defect.service} {defect.call}: {defect.why}" for defect in defects),
        report=report, shape=", ".join(f'"{defect.id}": "title" or null' for defect in defects),
    )


def match(run: Run) -> None:
    """Ask a model which planted defects the report describes."""
    defects = read_defects(key_dir(run))
    report = (run.artifacts.parent / "hunt" / "report.md").read_text(encoding="utf-8")
    events = claude_turn(run, match_prompt(defects, report), cwd=run.workdir("match"), power="medium", tools="", log_name="judge")
    run.write_json(run.artifacts / "match.json", read_match(str(result_of(events).get("result")), defects))


def score_hunt(run: Run) -> Score:
    hunted, matched = run.artifacts.parent / "hunt" / "hunt.json", run.artifacts.parent / "match" / "match.json"
    if not hunted.is_file():
        return Score(headline="no report: the round did not reach the end of the QA")
    spent = run.read_json(hunted)
    cost = f"${spent['usd']:.2f}, {spent['minutes']:.0f} min"
    if not matched.is_file():
        return Score(headline=f"report not judged, {cost}", data=spent)
    defects, found = read_defects(key_dir(run)), run.read_json(matched)

    def caught(rows: list[Defect]) -> str:
        return f"{sum(1 for row in rows if found[row.id])}/{len(rows)}"

    behind = [row for row in defects if row.book]
    detail = [
        f"  {row.id:<3} {'caught' if found[row.id] else 'MISSED':<7} {row.service} {row.call}: {found[row.id] or row.why}"
        for row in sorted(defects, key=lambda row: bool(found[row.id]))
    ]
    return Score(
        headline=f"{'SPOILED  ' if spent['out_of_bounds'] else ''}caught {caught(defects)}  "
                 f"(calls with a book {caught(behind)}, without {caught([row for row in defects if not row.book])})  {cost}",
        detail=tuple(detail), data={**spent, "matched": found},
        caveats=tuple(f"the round is spoiled: {what}" for what in spent["out_of_bounds"]),
    )
