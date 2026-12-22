"""Every declared task can start: it loads, its setup steps run, and its answer key is out of reach."""

from __future__ import annotations

import dataclasses
import logging
import subprocess
from pathlib import Path

import pytest
from ostler import Ostler
from paddock import loader, runner
from paddock.registry import Step
from paddock.tasks import greenfield as gf
from workhorse_workflows.author.request.request import read_request

ROOT = Path(__file__).resolve().parents[1]
SETUP = {"pin_config", "install_agents", "strip_books", "strip_markdown_book"}
ONE_OF_EACH_SETUP = ("event-viewer/gold", "event-viewer/book-viewer", "ticket-desk/book-flow", "ticket-desk/book-flow-codex",
                     "ticket-desk/book-flow-mobile-gateway-owned")
CANNOT_LOAD = {"claims-api": "frozenapp"}


def loaded():
    benchmarks, _ = loader.load_all(ROOT)
    return {f"{bench.name}/{task.name}": (bench, task) for bench in benchmarks for task in bench.tasks}


TASKS = loaded()


def play(tmp_path: Path, name: str, steps: tuple[Step, ...]):
    bench, task = TASKS[name]
    result = runner.execute(bench, dataclasses.replace(task, steps=steps, score=None), root=tmp_path, pin_project=False, echo=False)
    assert [(o.name, o.status, o.error) for o in result.outcomes] == [(s.name, "ok", "") for s in steps]
    return result


def test_every_benchmark_loads_except_the_ones_its_readme_names():
    _, broken = loader.load_all(ROOT)
    assert {name: reason in str(broken.get(name)) for name, reason in CANNOT_LOAD.items()} == dict.fromkeys(CANNOT_LOAD, True)
    assert set(broken) == set(CANNOT_LOAD)


@pytest.mark.parametrize("name", ONE_OF_EACH_SETUP)
def test_the_setup_runs_and_no_removed_book_stays_in_history(name: str, tmp_path: Path):
    _, task = TASKS[name]
    result = play(tmp_path, name, tuple(step for step in task.steps if step.name in SETUP))
    if not any(step.name.startswith("strip") for step in task.steps):
        return
    artifacts = result.stage / "artifacts"
    kept = subprocess.run(["git", "ls-files"], cwd=artifacts, capture_output=True, text=True, check=True).stdout.split()
    ever = subprocess.run(["git", "log", "--all", "--name-only", "--format="], cwd=artifacts, capture_output=True, text=True, check=True).stdout.split()
    assert set(ever) == set(kept)
    assert not subprocess.run(["git", "fsck", "--unreachable", "--no-reflogs"], cwd=artifacts, capture_output=True, text=True, check=True).stdout


def test_a_round_that_writes_a_book_finds_the_design_and_no_book(tmp_path: Path):
    _, task = TASKS["ticket-desk/book-flow"]
    result = play(tmp_path, "ticket-desk/book-flow", tuple(step for step in task.steps if step.name in SETUP))
    left = {path.name for path in (result.stage / "artifacts" / "services").glob("*/*")}
    assert left == {"systems"}


@pytest.mark.parametrize("name", [name for name in TASKS if name.startswith("ticket-desk/book-flow")])
def test_a_book_round_restarts_a_stack_and_reads_a_service_that_exist(name: str, monkeypatch: pytest.MonkeyPatch):
    bench, task = TASKS[name]
    module = task.steps[-1].fn.__globals__
    seen: list[Path] = []

    def record(argv, cwd=None, **_):
        if cwd is not None:
            seen.append(Path(cwd))
        return subprocess.CompletedProcess(argv, 0, "", "")

    monkeypatch.setattr(module["subprocess"], "run", record)
    repos = {path.name: path for path in bench.data.iterdir()}
    module["_reseed"](type("Stage", (), {"repos": repos}))
    assert seen and all((folder / "Makefile").is_file() for folder in seen)
    assert (repos[task.inputs["repo"]] / task.inputs["source_folder"]).is_dir()


@pytest.mark.parametrize("name", ["link-shortener/link-shortener"])
def test_a_greenfield_round_scaffolds_its_repo_and_its_milestone_is_ready(name: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    _, task = TASKS[name]
    fixture = task.steps[-1].fn.__globals__["FIXTURE"]
    found = []

    def init(run):
        gf.run_init(run, fixture)
        monkeypatch.setenv("STABLEMATE_CONFIG", str(run.config))
        ostler = Ostler(gf.code_of(run, fixture))
        milestone = ostler.approved_milestone()
        found.extend(ostler.milestone_readiness(milestone.name))
        request = read_request(logging.getLogger(__name__), str(milestone.path.parent))
        assert request.lines and request.decisions

    play(tmp_path, name, (task.steps[0], Step("init", init)))
    assert [finding.message for finding in found if finding.severity == "error"] == []


@pytest.mark.xfail(strict=True, reason="the replay pins name commits, and a fixture of plain files has one commit")
def test_a_replay_round_enters_at_commits_that_exist(tmp_path: Path):
    _, task = TASKS["expense-split/expense-split"]
    fixture = task.steps[-1].fn.__globals__["FIXTURE"]
    result = play(tmp_path, "expense-split/expense-split", (task.steps[0],))
    repo = result.stage / "expense-split"
    assert (repo / ".git").exists()
    found = [subprocess.run(["git", "cat-file", "-e", commit], cwd=repo, capture_output=True).returncode
             for pin in fixture.pins for commit in pin.commits.values()]
    assert not any(found)
