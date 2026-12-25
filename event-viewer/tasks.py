"""event-viewer: does a book prove the outside services an app leans on, through the stand-in?

The data is the event viewer, four services in one repository, each with a book of its own. `viewer` is one
Go program: it serves the API that lists the newest events, and handles the queue that EventBridge feeds.
`web` is the SvelteKit page over it. `evctl` is the command-line tool that lists and sends events. `infra` is
the terraform that deploys them, on floci locally. Sign-in goes through zeroauthy and the LaunchDarkly flag
`show-event-detail` hides a column. The committed books are the answer key, one set of dependencies each.

`gold` holds the committed books against the code, plays them on a stack of their own and scores the findings. It
then plays the viewer's book with each patch of `FAULTS`, which must turn red. It is the baseline a written book is held against, and the check that the stack still comes up.
`book-viewer` deletes every book, has the okf-book workflow write the viewer's book from the code, then plays
it the same way. Its headline gives what the written book played, the findings left in it and the faults it turned red on.
`catch-up` stamps the committed books, then commits the three code changes of `changes/` one at a time and runs
the okf-book catch-up after each. It scores which books the run rewrote against what `CHANGES` expects.
`bugs` plays the committed books on the sound app, then their scenarios with one patch of `bugs/` at a time. It scores
how many plays report the bug at the use case of the manual where a person meets it, against what `BUGS` expects.
`review` sends one agent to find the same bugs by reading the code against the books, with nothing running.
`review-quiet` does the same with the bugs of `quiet/`, which only the books give away, among code that looks wrong and is right.
"""

from __future__ import annotations

import json
import os
import re
import shutil
import sys
import time
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[1]))  # code_review.py serves several benchmarks

import code_review
import yaml

from paddock import Run, Score, score, step, task
from paddock.errors import RoundInterrupted
from paddock.tasks import forensics as fx
from paddock.tasks import stablemate as sm

HERE = Path(__file__).resolve().parent

BOOKS = tuple(f"services.event_viewer.{name}" for name in ("web", "viewer", "evctl", "infra"))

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

BUGS = {
    "oldest-first": "events-page.md#U1",
    "same-second-shuffled": "events-page.md#U1",
    "no-refresh": "events-page.md#U2",
    "detail-unreadable": "events-page.md#U3",
    "detail-switch-needs-reload": "events-page.md#U3",
    "sign-in-every-time": "events-page.md#U4",
    "blank-when-empty": "events-page.md#U5",
    "counted-twice": "events-page.md#U6",
    "too-many-rows": "events-page.md#U7",
    "rows-lost-when-down": "events-page.md#U8",
    "warning-stays": "events-page.md#U8",
    "filter-by-prefix": "evctl.md#U2",
    "new-proof-refused": "evctl.md#U3",
    "blank-order-sent": "evctl.md#U4",
}

FAULTS = ("refused-reader-served", "switch-ignored", "type-and-source-swapped")

MARKS = ("STAMPS", "VERIFIED")

WHO = ("-c", "user.name=bench", "-c", "user.email=bench@example.com")

REPORT = re.compile(r"^services\.\S+ on local: (?P<findings>\d+) findings?\n  (?P<counts>.+)$", re.MULTILINE)

SCENARIOS = {"evctl": tuple(f"EvctlU{number}" for number in range(1, 5)), "web": tuple(f"EventsPageU{number}" for number in range(1, 9))}

FOUND = re.compile(r"^(?P<kind>[A-Z][a-z]+) {2,}\S.*$", re.MULTILINE)

USE = re.compile(r"[\w-]+\.md#U\d+")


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


@step(name="play_faults")
def play_faults_gold(run: Run) -> None:
    _plant(run, FAULTS, {"viewer": ()}, {})


@step(name="accept")
def accept_gold(run: Run) -> None:
    _hold(run, _gold_verdict(run))


@score()
def gold_score(run: Run) -> Score:
    return _gold_verdict(run)


def _gold_verdict(run: Run) -> Score:
    headline, detail, green = _verdict(_plays(run, "play_gold"), BOOKS)
    faults, fault_detail, shown = _shown(run)
    return Score(headline=f"{headline}, {faults}", detail=(*detail, *fault_detail),
                 data={"green": green, "expected": len(BOOKS), "shown": shown})


task(name="bugs", lock="event-viewer-stack")


@step(name="pin_config")
def pin_config_bugs(run: Run) -> None:
    sm.pin_config(run)


def _met(run: Run, state: str, plays: dict[str, tuple[str, ...]]) -> dict[str, object]:
    """What the plays of one state of the app report: the use cases a bug broke, and every other finding.
    A book given no journey is played whole."""
    env = {**_env(run), "OSTLER_ENV_HOME": str(run.workdir("ostler") / "environments")}
    uses: list[str] = []
    others: list[str] = []
    exits: dict[str, int] = {}
    up = run.cli(*_ostler(run), "book", "up", "--fresh", cwd=run.repo, env=env, log_name=f"up-{state}", timeout=1800)
    try:
        if up.returncode == 0:
            for name, journeys in plays.items():
                named = [word for journey in journeys for word in ("--journey", journey)]
                done = run.cli(*_ostler(run), "book", "run", f"services.event_viewer.{name}", *named, cwd=run.repo, env=env,
                               log_name=f"run-{state}-{name}", timeout=1800)
                exits[name] = done.returncode
                for found in FOUND.finditer(done.log.read_text(encoding="utf-8")):
                    use = USE.search(found[0]) if found["kind"] == "Bug" else None
                    (uses if use else others).append(use[0] if use else found[0])
    finally:
        run.cli(*_ostler(run), "book", "down", cwd=run.repo, env=env, log_name=f"down-{state}", timeout=600)
    return {"up": up.returncode, "exits": exits, "uses": uses, "others": others}


def _plant(run: Run, bugs: tuple[str, ...], plays: dict[str, tuple[str, ...]], met: dict[str, dict[str, object]]) -> None:
    """Play the app with one patch at a time, and keep what was met after every one."""
    for bug in bugs:
        patch = str(HERE / "bugs" / f"{bug}.patch")
        sm.git("apply", patch, cwd=run.repo)
        try:
            met[bug] = _met(run, bug, plays)
        finally:
            sm.git("apply", "--reverse", patch, cwd=run.repo)
        (run.artifacts / "met.json").write_text(json.dumps(met, indent=2), encoding="utf-8")


def _shown(run: Run) -> tuple[str, list[str], list[str]]:
    """The headline part, one line per fault, and the faults the viewer's book turned red on."""
    path = run.artifacts.parent / "play_faults" / "met.json"
    met = json.loads(path.read_text(encoding="utf-8")) if path.is_file() else {}
    exits = {fault: met.get(fault, {}).get("exits", {}).get("viewer") for fault in FAULTS}
    shown = [fault for fault, code in exits.items() if code == 1]
    told = {0: "stayed green", 1: "turned red", None: "not played"}
    detail = [f"fault {fault}: {told.get(code, 'did not finish its play')}" for fault, code in exits.items()]
    return f"faults shown {len(shown)}/{len(FAULTS)}", detail, shown


def _key_reads(runs: list[Path]) -> list[str]:
    """The archived files of these runs that name the committed books or the bugs, which a written book is judged by."""
    marks = [f"{HERE.name}/{name}".encode() for name in ("bench/artifacts/services", "bugs")]
    return [path.relative_to(run_dir).as_posix() for run_dir in runs for path in sorted(run_dir.rglob("*"))
            if path.is_file() and not path.is_symlink() and any(mark in path.read_bytes() for mark in marks)]


@step(name="play_bugs")
def play_bugs(run: Run) -> None:
    """Play every book on the sound app, then the scenarios on each bug alone, and keep what was met after every one."""
    _plant(run, tuple(BUGS), SCENARIOS, {"sound": _met(run, "sound", {"viewer": (), "evctl": (), "web": ()})})


@score()
def bugs_score(run: Run) -> Score:
    path = run.artifacts.parent / "play_bugs" / "met.json"
    met = json.loads(path.read_text(encoding="utf-8")) if path.is_file() else {}
    sound = met.pop("sound", {"up": None, "exits": {}, "uses": [], "others": []})
    broken = [name for name, code in sound["exits"].items() if code not in (0, 1)]
    alarms = [*sound["uses"], *sound["others"], *(f"{name} did not finish its play" for name in broken)]
    caught = [bug for bug, use in BUGS.items() if use in met.get(bug, {}).get("uses", ())]
    detail = [f"sound app: {alarm}" for alarm in alarms]
    for bug, use in BUGS.items():
        seen = met.get(bug)
        told = "not played" if seen is None or seen["up"] != 0 else (
            f"{', '.join(dict.fromkeys(seen['uses'])) or 'no use case broken'}; {len(seen['others'])} other findings")
        detail.append(f"{bug}: {'caught' if bug in caught else 'MISSED'} at {use}: {told}")
    ready = sound["up"] == 0
    headline = f"{len(caught)} of {len(BUGS)} planted bugs caught, {len(alarms)} false alarms on the sound app"
    return Score(headline=headline if ready else "the sound app did not come up", detail=tuple(detail),
                 data={"caught": caught, "planted": len(BUGS), "alarms": alarms, "met": met})


task(name="book-viewer", lock="event-viewer-stack",
     inputs={"service": "viewer", "kind": "api,cli", "source_folder": "viewer"})


@step(name="pin_config")
def pin_config_book(run: Run) -> None:
    sm.pin_config(run)


@step(name="strip_books")
def strip_books(run: Run) -> None:
    """Delete every book and what they share from the files and the history, and keep the stack and the vendors' books."""
    for name in (*BOOKS, "services.event_viewer.shared"):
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
    _play(run, (f"services.event_viewer.{run.inputs['service']}",))


@step(name="play_faults")
def play_faults_written(run: Run) -> None:
    _plant(run, FAULTS, {"viewer": ()}, {})


@score()
def book_score(run: Run) -> Score:
    module = f"services.event_viewer.{run.inputs['service']}"
    headline, detail, green = _verdict(_plays(run, "play_written"), (module,))
    spent_path = run.artifacts.parent / "write_book" / "spent.json"
    spent = json.loads(spent_path.read_text(encoding="utf-8")) if spent_path.is_file() else {}
    found = sorted(path.parent for path in (run.artifacts.parent / "write_book" / "runs").glob("*/run.json"))
    flows = fx.flow_costs(found[-1]) if found else []
    usd = sum(float(str(row["usd"])) for row in flows)
    faults, fault_detail, shown = _shown(run)
    return Score(
        headline=f"workflow exit {spent.get('exit')}, {headline}, {faults}, ${usd:.2f}, {spent.get('minutes', 0):.0f} min",
        detail=(*detail, *fault_detail, *fx.flow_cost_lines(flows)),
        caveats=tuple(f"the round read the committed books or the bugs: {name}" for name in _key_reads(found)),
        data={"green": green, "expected": 1, "shown": shown, "spent": spent, "flows": flows, "usd": usd},
    )


task(name="catch-up", lock="event-viewer-stack")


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
    sm.git("apply", str(HERE / "changes" / f"{change}.patch"), cwd=run.repo)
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
    books = artifacts / "services" / "event_viewer"
    touched = {name: [path for path in sm.git("diff", "--name-only", before, "--", f"services/event_viewer/{name}", cwd=artifacts).split()]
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


def _reviewed(_: Run) -> list[code_review.Bug]:
    """Every patch of `bugs/`, with what `bugs.yml` says it breaks."""
    told = yaml.safe_load((HERE / "bugs" / "bugs.yml").read_text(encoding="utf-8"))
    return [code_review.Bug(name, " ".join(why.split()), (HERE / "bugs" / f"{name}.patch").read_text(encoding="utf-8")) for name, why in told.items()]


code_review.declare(code_review.Product(code="event-viewer", bugs=_reviewed, key=("bugs", "changes", "quiet")))


def _quiet(kind: str) -> list[code_review.Bug]:
    """The `bugs` or the `traps` of `quiet/cases.yml`, each with its patch when it has one."""
    folder = HERE / "quiet"
    told = yaml.safe_load((folder / "cases.yml").read_text(encoding="utf-8"))[kind]
    patches = {path.stem: path.read_text(encoding="utf-8") for path in folder.glob("*.patch")}
    return [code_review.Bug(name, " ".join(case["why"].split()), patches.get(name, "")) for name, case in told.items()]


code_review.declare(
    code_review.Product(code="event-viewer", bugs=lambda _: _quiet("bugs"), traps=lambda _: _quiet("traps"), key=("bugs", "changes", "quiet")),
    "review-quiet",
)
