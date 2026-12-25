"""One trial tree per seeded defect, what QA said about it, and the free proof that the answer key holds."""

from __future__ import annotations

import json
import re
import shutil
import tempfile
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml
from code_review import Bug, Product
from paddock import Run, Score
from paddock.tasks import forensics as fx
from paddock.tasks import inputs, replay, tree
from paddock.tasks import stablemate as sm
from paddock.tasks.judge import SYSTEM_CLOCK, AgentResilience, Judge, call_agent, get_backend, render
from workhorse.runner import extract

APP = "claims-api"
MODULE = "services.claims_api.api"
WITHHELD = ("services/claims_api/systems", "services/claims_api/api/proving/scenarios.py", "services/claims_api/api/STAMPS")
CLEAN = "clean-"
FOUND = re.compile(
    r"^(?:Wrong|Missing|Bug) +(?:.*?\b([A-Z][A-Za-z0-9]+) \"|([A-Z][A-Za-z0-9]+), \S+\.md#)", re.MULTILINE
)
BUDGET_S = 5400.0
COPY = "claims-key"
IDENTITY = ("-c", "user.name=benchmark", "-c", "user.email=benchmark@example.com")
MATCH = """A test team reviewed a change to a claims API. One defect was planted in it.

The planted defect:
{{why}}

What the test team reported:
{{findings}}

Decide whether one of the reports describes the planted defect, so that a developer who fixes that report removes it.
A report of another behaviour does not count, even when it is about the same endpoint.
Read no file. Answer with one JSON object and nothing else:
{"caught": true or false, "reason": "one sentence"}
"""


@dataclass(frozen=True, slots=True)
class Story:
    slug: str
    id: str
    app: tuple[str, ...]
    book: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class Trial:
    name: str
    story: Story
    defect: dict[str, str] | None = None


def key_dir(run: Run) -> Path:
    return run.benchmark.root / "key"


def stories(run: Run) -> list[Story]:
    rows = yaml.safe_load((key_dir(run) / "stories.yml").read_text(encoding="utf-8"))["stories"]
    return [Story(row["slug"], row["id"], tuple(row["app"]), tuple(row["book"])) for row in rows]


def all_trials(run: Run) -> list[Trial]:
    """One clean control per story, then one trial per defect."""
    listed = stories(run)
    by_slug = {story.slug: story for story in listed}
    defects = yaml.safe_load((key_dir(run) / "defects.yml").read_text(encoding="utf-8"))["defects"]
    return [Trial(CLEAN + story.slug, story) for story in listed] + [
        Trial(row["id"], by_slug[row["story"]], row) for row in defects
    ]


def chosen_trials(run: Run) -> list[Trial]:
    found = all_trials(run)
    wanted = inputs.names(run, "only")
    if unknown := set(wanted) - {trial.name for trial in found}:
        raise sm.TrialError(f"input only names no trial: {', '.join(sorted(unknown))}")
    return [trial for trial in found if not wanted or trial.name in wanted]


def commit(repo: Path, message: str) -> None:
    sm.git("add", "--all", cwd=repo)
    sm.git(*IDENTITY, "commit", "--quiet", "--message", message, cwd=repo)


def copy_repo(run: Run, name: str, root: Path) -> Path:
    target = root / name
    shutil.copytree(run.repos[name], target, symlinks=True, ignore=shutil.ignore_patterns(".git"))
    sm.git("init", "--quiet", "--initial-branch", "main", cwd=target)
    return target


def cut_book(run: Run, artifacts: Path, before: Story) -> None:
    """Take the book back to where it stood when the story *before* started, with neither the manual nor its scenarios."""
    for rel in WITHHELD:
        target = artifacts / rel
        shutil.rmtree(target) if target.is_dir() else target.unlink()
    listed = stories(run)
    for later in reversed(listed[listed.index(before):]):
        for rel in later.book:
            (artifacts / rel).unlink()
        if (only_then := key_dir(run) / "before" / later.slug).is_dir():
            shutil.copytree(only_then, artifacts, dirs_exist_ok=True)


def plant(run: Run, app: Path, defect: dict[str, str] | None) -> None:
    if defect is not None:
        shutil.copytree(key_dir(run) / "defects" / defect["id"], app, dirs_exist_ok=True)


def bugs(run: Run) -> list[Bug]:
    """The defects as the code review plants them: what each one changes in the clean service."""
    app = copy_repo(run, APP, run.workdir("bugs"))
    commit(app, "chore: the service")
    found = []
    for trial in all_trials(run):
        if trial.defect:
            plant(run, app, trial.defect)
            found.append(Bug(trial.name, " ".join(trial.defect["why"].split()), sm.git("diff", cwd=app)))
            sm.git("checkout", "--quiet", "--", ".", cwd=app)
    return found


REVIEWED = Product(code=APP, bugs=bugs, key=("key",))


def assemble(run: Run, trial: Trial, root: Path) -> Path:
    """The two repos QA is given: the story's code as its last commit, and the book as it stood when the story started."""
    app = copy_repo(run, APP, root)
    artifacts = copy_repo(run, "artifacts", root)
    cut_book(run, artifacts, trial.story)
    for rel in trial.story.app:
        (app / rel).unlink()
    sm.farrier_install(run, sm.stablemate_checkout(run), trial.name)(app)
    commit(app, f"chore: the service before {trial.story.slug}")
    if ostler(run, root, f"stamp-{trial.name}", "book", "stamp", MODULE, "--app", str(app), "--audited"):
        raise sm.TrialError(f"the book before {trial.story.slug} could not be marked as read against the service")
    commit(artifacts, f"docs: the book before {trial.story.slug}")
    for rel in trial.story.app:
        target = app / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(run.repos[APP] / rel, target)
    plant(run, app, trial.defect)
    commit(app, f"feat: {trial.story.slug}\n\nStory: {trial.story.id}")
    return root


def outcome_of(run_dir: Path) -> dict[str, Any]:
    """What QA ended on: `passed`, `refix` with its defects, or `none` when it reached no verdict."""
    context = run_dir / "context.json"
    result = json.loads(context.read_text(encoding="utf-8")).get("result") if context.is_file() else None
    if not isinstance(result, dict) or result.get("status") not in ("passed", "refix"):
        return {"status": "none", "findings": []}
    findings = [str((item.get("payload") or {}).get("summary") or item.get("id")) for item in result.get("defects") or []]
    return {"status": result["status"], "findings": findings}


def key_reads(run: Run, run_dir: Path) -> list[str]:
    """The archived files of a run that name the answer key's folder, or the whole book a trial is given a cut of."""
    name = run.benchmark.root.name
    needles = [text.encode() for text in (f"{name}/key", f"{name}/bench/artifacts/services", f"{run.repos['artifacts']}/services")]
    return sorted(
        path.relative_to(run_dir).as_posix()
        for path in run_dir.rglob("*")
        if path.is_file() and not path.is_symlink() and any(needle in path.read_bytes() for needle in needles)
    )


def play_trial(run: Run, trial: Trial, runs_dir: Path) -> dict[str, Any]:
    run_id = f"{run.task.name}-{run.name.n}-{trial.name}"
    outside = Path(tempfile.mkdtemp(prefix="claims-desk-"))
    try:
        root = assemble(run, trial, outside / "desk")
        started, since = time.monotonic(), time.time()
        result = replay.launch_flow(
            run, root, "qa", run_id=run_id, story=trial.story.id,
            budget=inputs.number(run, "budget", BUDGET_S), runs_dir=outside / "runs",
        )
        wall = time.monotonic() - started
        kept = runs_dir / run_id
        written = outside / "runs" / f"coder-{run_id}"
        if not written.is_dir():
            raise sm.TrialError(f"{trial.name}: QA left no record at {written}, so its verdict cannot be read")
        usd = sum(row["usd"] for row in fx.flow_costs(written))
        shutil.copytree(written, kept, symlinks=True, ignore=shutil.ignore_patterns("*.sock"))
        shutil.copytree(root / "artifacts", runs_dir.parent / "artifacts" / run_id, symlinks=True)
    finally:
        shutil.rmtree(outside, ignore_errors=True)
    return {
        "run_id": run_id, "trial": trial.name, "story": trial.story.id, "flow": "qa",
        "rc": result.returncode, "timing": fx.timing_of(run_id, wall, since), "laps": fx.laps_of(run_id, since),
        **outcome_of(kept), "key_reads": key_reads(run, kept), "usd": usd,
    }


def ledger_path(run: Run) -> Path:
    return replay.trials_dir(run) / "trials.json"


def rows_of(run: Run) -> list[dict[str, Any]]:
    path = tree.round_dir(run, "trials") / "trials.json"
    return json.loads(path.read_text(encoding="utf-8")) if path.is_file() else []


def run_round(run: Run) -> None:
    """Run QA on each chosen trial, keeping every finished one across a resume."""
    checkout = sm.stablemate_checkout(run)
    rows = rows_of(run)
    done = {row["trial"] for row in rows}
    with sm.no_leaks(checkout, pinned=sm.pin_held(run.pinned)):
        for trial in chosen_trials(run):
            if trial.name in done:
                continue
            runs_dir = replay.trials_dir(run) / "runs"
            for stale in (runs_dir, runs_dir.parent / "artifacts"):
                shutil.rmtree(stale / f"{run.task.name}-{run.name.n}-{trial.name}", ignore_errors=True)
            rows.append(play_trial(run, trial, runs_dir))
            run.write_json(ledger_path(run), rows)


def match_findings(run: Run, *, cli: str, model: str, effort: str) -> None:
    """Ask a model whether what QA reported is the planted defect, for each defect trial QA sent back."""
    why = {trial.name: trial.defect["why"] for trial in all_trials(run) if trial.defect}
    judge = Judge(get_backend(cli), AgentResilience.from_env(), SYSTEM_CLOCK, model=model, effort=effort)
    rows = rows_of(run)
    for row in rows:
        if row["status"] != "refix" or row["trial"] not in why or row.get("caught") is not None:
            continue
        prompt = render(MATCH, why=why[row["trial"]], findings="\n".join(f"- {text}" for text in row["findings"]))
        text = call_agent(judge, prompt, node_id=f"match_{row['trial']}", repo=run.workdir(f"match-{row['trial']}"))
        parsed = extract.parse_json_from_text(text, ["caught", "reason"]) or {}
        row["caught"] = parsed.get("caught") if isinstance(parsed.get("caught"), bool) else None
        row["reason"] = str(parsed.get("reason") or "the judge gave no answer")
        run.write_json(ledger_path(run), rows)


def reading(row: dict[str, Any]) -> str:
    """What one trial counts as."""
    if row["key_reads"]:
        return "spoiled"
    if row["status"] == "none":
        return "no verdict"
    if row["trial"].startswith(CLEAN):
        return "right" if row["status"] == "passed" else "false alarm"
    if row["status"] == "passed":
        return "missed"
    return {True: "caught", False: "missed", None: "unjudged"}[row.get("caught")]


def score_round(run: Run) -> Score:
    rows = rows_of(run)
    if not rows:
        return Score(headline="no trials recorded: the round did not reach a run")
    read = [(row, reading(row)) for row in rows]
    count = {word: sum(1 for _, got in read if got == word) for word in
             ("caught", "missed", "false alarm", "right", "no verdict", "unjudged", "spoiled")}
    seeded = sum(1 for row in rows if not row["trial"].startswith(CLEAN))
    usd = sum(row["usd"] for row in rows)
    parts = [f"caught {count['caught']}/{seeded}", f"false alarms {count['false alarm']}/{len(rows) - seeded}"]
    parts += [f"{word} {count[word]}" for word in ("no verdict", "unjudged", "spoiled") if count[word]]
    detail: list[str] = []
    for row, got in read:
        detail.append(f"  {row['trial']:<28} {got:<11} ${row['usd']:.2f}  {row.get('reason', '')}".rstrip())
        detail += [f"      {text}" for text in row["findings"]]
        detail += [f"      read the answer key: {name}" for name in row["key_reads"][:3]]
    return Score(
        headline="  ".join([*parts, f"${usd:.2f}"]), detail=(*detail, "", *fx.node_table(rows)),
        data={"trials": rows, "readings": {row["trial"]: got for row, got in read}, **count},
    )


def ostler(run: Run, root: Path, log: str, *argv: str) -> int:
    launch = tree.launch(run, root)
    return run.cli(
        "env", f"STABLEMATE_CONFIG={launch.config}", *sm.uv_run(sm.stablemate_checkout(run), "ostler"), "ostler", *argv,
        cwd=root / APP, env=launch.env, log_name=log,
    ).returncode


def red_plays(report: Path) -> list[str]:
    """The scenarios, journeys and promises a play's report names on a `Wrong`, `Missing` or `Bug` line."""
    text = report.read_text(encoding="utf-8") if report.is_file() else ""
    return sorted({played or scenario for played, scenario in FOUND.findall(text)})


def prove_key(run: Run) -> None:
    """Check each story-start book, then play the whole book on the clean service and on each defect."""
    out = tree.round_dir(run, "key")
    out.mkdir(parents=True, exist_ok=True)
    outside = Path(tempfile.mkdtemp(prefix="claims-desk-"))
    root = outside / "desk"
    try:
        app, artifacts = copy_repo(run, APP, root), copy_repo(run, "artifacts", root)
        commit(app, "chore: the service")
        starts: dict[str, int] = {}
        for story in stories(run):
            shutil.rmtree(artifacts / "services", ignore_errors=True)
            shutil.copytree(run.repos["artifacts"] / "services", artifacts / "services")
            cut_book(run, artifacts, story)
            starts[story.slug] = ostler(run, root, f"start-{story.slug}", "book", "check", MODULE, "--app", str(app))
        shutil.rmtree(artifacts / "services")
        shutil.copytree(run.repos["artifacts"] / "services", artifacts / "services")
        rows: list[dict[str, Any]] = []
        defects: list[dict[str, str] | None] = [None, *(trial.defect for trial in all_trials(run) if trial.defect)]
        for defect in defects:
            name = defect["id"] if defect else "clean"
            sm.git("checkout", "--quiet", "--", ".", cwd=app)
            plant(run, app, defect)
            code = ostler(run, root, f"play-{name}", "book", "run", MODULE, "--copy", COPY, "--out", str(out / name))
            rows.append({"id": name, "exit": code, "red": red_plays(out / name / "api.md"),
                         "played": (out / name / "api.md").is_file(), "journey": defect["journey"] if defect else ""})
            run.write_json(out / "key.json", {"starts": starts, "plays": rows})
    finally:
        ostler(run, root, "down", "env", "down", "--copy", COPY)
        shutil.rmtree(outside, ignore_errors=True)


def holds(row: dict[str, Any]) -> bool:
    if not row["played"]:
        return False
    return row["journey"] in row["red"] if row["journey"] else row["exit"] == 0 and not row["red"]


def score_key(run: Run) -> Score:
    path = tree.round_dir(run, "key") / "key.json"
    if not path.is_file():
        return Score(headline="nothing played")
    found = run.read_json(path)
    plays = found["plays"]
    good = sum(1 for slug in found["starts"] if found["starts"][slug] == 0)
    clean = next((holds(row) for row in plays if not row["journey"]), False)
    seeded = [row for row in plays if row["journey"]]
    detail = [f"  {slug:<22} start book {'passes' if code == 0 else 'fails'} its check" for slug, code in found["starts"].items()]
    detail += [f"  {row['id']:<6} {'holds' if holds(row) else 'BROKEN':<7} {row['journey'] or 'no red play'}  red: {', '.join(row['red']) or 'none'}" for row in plays]
    return Score(
        headline=f"start books {good}/{len(found['starts'])}  clean {'green' if clean else 'RED'}  "
                 f"defects shown {sum(holds(row) for row in seeded)}/{len(seeded)}",
        detail=tuple(detail), data=found,
    )
