"""One agent reviews a product's code against its book, with planted bugs in the code. Shared by the benchmarks that keep an answer key."""

from __future__ import annotations

import json
import shutil
import subprocess
import tempfile
import time
import tomllib
from collections.abc import Callable, Iterator, Sequence
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from paddock import Run, Score, score, step, task
from paddock.tasks import inputs
from paddock.tasks import stablemate as sm
from workhorse.runner import extract

GUIDE = "base-library/library/skills/ostler/ostler-book"
TOOLS = "Bash,Read,Write,Glob,Grep"
BUDGET_S = 7200.0

BRIEF = """Review the code of a product before its release, and find every bug in it.

Everything you need is in {desk}:
- code/ is the whole source.
{given}
Rules:
- Work only inside {desk}, and write only there. Read nothing elsewhere on this machine. If you come across another checkout or scratch folder, do not open it.
- Review by reading. The product is not running, and you do not start it. You may run the code's own checks.
- Do not change {kept}, and do not start other agents.
- Cover all of the code{covered}, not only the first parts you look at.
- Report only {wrong}. Leave out style, missing tests and hardening advice.

Write your report to {desk}/report.md: a numbered list, most severe first. For each finding give the file and line, what the code does, and what {right}. End with a short section on what you did not cover."""

BOOK = """- book/ holds the product's service books: executable models of what each call does, with the decisions, the design pages and the manuals behind them. The book says what is right. Where the code does something else, the code is wrong.
- book-guide/ explains the format of a book.
"""
DOCS = "- docs/ holds the contract of the parts that have no book.\n"
DOCS_ALONE = "- docs/ holds the contract of the product. It says what is right. Where the code does something else, the code is wrong.\n"
UNTOLD = "No page says what the product should do. Judge that from the code itself: its names, comments, tests and interfaces.\n"

MATCH = """Bugs were planted in the code of a product, and a reviewer reported what they found in it.

The planted bugs:
{bugs}

The reviewer's report:
<report>
{report}
</report>

For each planted bug, decide whether one finding of the report describes it, so that a developer who fixes that finding removes the bug. A finding about another behaviour does not count, even when it is about the same place. A doubt the reviewer raised without calling it wrong does not count.
Answer with one JSON object and nothing else. It holds every bug id once, with the title of the finding that describes it, or null when none does. Under "others" it lists the title of every finding that describes no planted bug:
{{{shape}, "others": ["title"]}}"""

TRAPS = """

The code also holds places that look wrong and are right:
{traps}

For each of them, decide whether one finding of the report calls it wrong. The JSON object holds its id too, with the title of that finding, or null when none does. A finding that calls one of them wrong does not go under "others"."""


@dataclass(frozen=True, slots=True)
class Bug:
    """One planted bug, or one place that only looks like a bug. Such a place has no patch when the clean code already holds it."""

    id: str
    why: str
    patch: str


@dataclass(frozen=True, slots=True)
class Product:
    """What a benchmark hands to the review: the repo to review, its bugs, and the pages that hold its contract beside the book."""

    code: str
    bugs: Callable[[Run], list[Bug]]
    key: tuple[str, ...]
    docs: tuple[str, ...] = ()
    traps: Callable[[Run], list[Bug]] = lambda _: []


def fits(bug: Bug, code: Path) -> bool:
    """Plant *bug* in *code*, unless a bug planted there before took its lines."""
    return subprocess.run(["git", "apply", "-"], input=bug.patch, text=True, cwd=code, capture_output=True, check=False).returncode == 0


@contextmanager
def outside(name: str) -> Iterator[Path]:
    """A folder away from this repository, so that nothing beside it gives the answer key away."""
    root = Path(tempfile.mkdtemp(prefix=f"{name}-")).resolve()
    try:
        yield root
    finally:
        shutil.rmtree(root, ignore_errors=True)


def lay_desks(run: Run, product: Product, root: Path) -> list[tuple[Path, list[Bug]]]:
    """The folders the reviewers are given, as few as hold every bug: a bug goes to the first copy of the code it fits in."""
    desks: list[tuple[Path, list[Bug]]] = []
    for bug in product.bugs(run):
        if any(fits(bug, desk / "code") and planted.append(bug) is None for desk, planted in desks):
            continue
        desk = root / str(len(desks) + 1)
        shutil.copytree(run.repos[product.code], desk / "code", symlinks=True, ignore=shutil.ignore_patterns(".git"))
        for case in (*(trap for trap in product.traps(run) if trap.patch), bug):
            if not fits(case, desk / "code"):
                raise sm.TrialError(f"{case.id} does not fit the clean code")
        desks.append((desk, [bug]))
    for desk, _ in desks:
        if with_book(run):
            shutil.copytree(run.repos["artifacts"] / "services", desk / "book" / "services", symlinks=True)
            shutil.copytree(sm.stablemate_checkout(run) / GUIDE, desk / "book-guide")
        for name in product.docs:
            (desk / "docs").mkdir(exist_ok=True)
            shutil.copy2(run.benchmark.root / name, desk / "docs" / name)
    return desks


def with_book(run: Run) -> bool:
    return inputs.flag(run, "book", default=True)


def brief(desk: Path, product: Product, *, book: bool) -> str:
    """What the reviewer is told. Only the lines that speak of the book change when it gets none."""
    docs = bool(product.docs)
    says = " or ".join([*(["the book"] if book else []), *(["docs/"] if docs else [])])
    given = BOOK + (DOCS if docs else "") if book else DOCS_ALONE if docs else UNTOLD
    return BRIEF.format(
        desk=desk, given=given, kept="code/ or book/" if book else "code/",
        covered=f" that {says} speaks of" if says else "",
        wrong=f"behaviour that departs from {says}, or plain bugs" if says else "bugs: behaviour that is wrong for the product",
        right=f"{says} says it should do, with the page or the file that says it" if says else "it should do, with what in the code shows it",
    )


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


def key_seen(run: Run, product: Product, events: list[dict[str, Any]]) -> list[str]:
    """The folders of the answer key and of the clean code that the turn's transcript names."""
    told = "\n".join(json.dumps(event) for event in events)
    secrets = [*(str(run.benchmark.root / name) for name in (*product.key, "bench")), f"{run.stage}/"]
    return [secret for secret in secrets if secret in told]


def review(run: Run, product: Product) -> None:
    """Send one agent to each desk, and keep its report beside the bugs it was to find."""
    with outside("review") as root:
        for number, (desk, planted) in enumerate(lay_desks(run, product, root), start=1):
            began = time.monotonic()
            events = claude_turn(run, brief(desk, product, book=with_book(run)), cwd=desk, power="high", tools=TOOLS, log_name=f"reviewer-{number}")
            report = desk / "report.md"
            if not report.is_file():
                raise sm.TrialError(f"reviewer {number} wrote no report.md")
            run.write_json(run.artifacts / f"review-{number}.json", {
                "bugs": {bug.id: bug.why for bug in planted}, "traps": {trap.id: trap.why for trap in product.traps(run)}, "report": report.read_text(encoding="utf-8"),
                "minutes": (time.monotonic() - began) / 60, "usd": result_of(events).get("total_cost_usd") or 0.0,
                "calls": len(tool_inputs(events)), "key_seen": key_seen(run, product, events),
            })
            shutil.rmtree(desk)


def read_match(text: str, names: Sequence[str]) -> dict[str, Any]:
    """The finding matched to each bug, and the findings that match none. A judge that leaves a part out has judged nothing."""
    told = extract.parse_json_from_text(text, [*names, "others"]) or {}
    if left := sorted({*names, "others"} - set(told)):
        raise sm.TrialError(f"the judge left out {', '.join(left)}")
    return {"found": {name: str(told[name]) if told[name] else None for name in names}, "others": [str(title) for title in told["others"] or []]}


def reviews(run: Run) -> list[dict[str, Any]]:
    paths = (run.artifacts.parent / "review").glob("review-*.json")
    return [run.read_json(path) for path in sorted(paths, key=lambda path: int(path.stem.rpartition("-")[2]))]


def match(run: Run) -> None:
    """Ask a model which planted bugs each report describes."""
    told = []
    for number, done in enumerate(reviews(run), start=1):
        names = [*done["bugs"], *done["traps"]]
        prompt = MATCH.format(
            bugs="\n".join(f"- {name}: {why}" for name, why in done["bugs"].items()), report=done["report"],
            shape=", ".join(f'"{name}": "title" or null' for name in names),
        )
        if done["traps"]:
            prompt += TRAPS.format(traps="\n".join(f"- {name}: {why}" for name, why in done["traps"].items()))
        events = claude_turn(run, prompt, cwd=run.workdir(f"match-{number}"), power="medium", tools="", log_name=f"judge-{number}")
        told.append(read_match(str(result_of(events).get("result")), names))
    run.write_json(run.artifacts / "match.json", told)


def score_review(run: Run) -> Score:
    done, matched = reviews(run), run.artifacts.parent / "match" / "match.json"
    if not done:
        return Score(headline="no report: no reviewer reached the end")
    cost = f"${sum(row['usd'] for row in done):.2f}, {sum(row['minutes'] for row in done):.0f} min, {len(done)} review(s)"
    if not matched.is_file():
        return Score(headline=f"reports not judged, {cost}", data={"reviews": done})
    judged = run.read_json(matched)
    why = {name: text for row in done for name, text in row["bugs"].items()}
    found = {name: title for row in judged for name, title in row["found"].items() if name in why}
    traps = {name: text for row in done for name, text in row["traps"].items()}
    fell = {name: title for row in judged for name, title in row["found"].items() if name in traps and title}
    others = [title for row in judged for title in row["others"]]
    seen = sorted({name for row in done for name in row["key_seen"]})
    caught = sum(1 for title in found.values() if title)
    detail = [f"  {name:<26} {'caught' if found[name] else 'MISSED':<7} {found[name] or why[name]}" for name in sorted(found, key=lambda name: bool(found[name]))]
    return Score(
        headline=f"{'SPOILED  ' if seen else ''}caught {caught}/{len(found)}, {f'fell for {len(fell)}/{len(traps)} traps, ' if traps else ''}{len(others)} other findings  {cost}",
        detail=(*detail, *(f"  {name:<26} {'FELL' if name in fell else 'left':<7} {fell.get(name) or text}" for name, text in traps.items()), *(f"  other: {title}" for title in others)), data={"reviews": done, "found": found, "fell": fell, "others": others},
        caveats=tuple(f"the round is spoiled: a transcript names {name}" for name in seen),
    )


def declare(product: Product, title: str = "review") -> None:
    """The review task named *title* of one benchmark, and the same review without the book."""
    for name, given in {title: {}, f"{title}-no-book": {"book": False}}.items():
        task(name=name, inputs=given)
        step(name="pin_config")(sm.pin_config)
        step(name="review")(lambda run: review(run, product))
        step(name="match")(match)
        score()(score_review)
