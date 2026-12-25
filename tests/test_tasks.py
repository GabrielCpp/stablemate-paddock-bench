"""Every declared task can start: it loads, its setup steps run, and its answer key is out of reach."""

from __future__ import annotations

import dataclasses
import inspect
import logging
import runpy
import subprocess
from pathlib import Path

import pytest
import yaml
from ostler import Ostler
from paddock import loader, runner
from paddock.registry import Step
from paddock.tasks import greenfield as gf
from paddock.tasks import replay
from workhorse.artifacts import ArtifactWriter
from workhorse_workflows.author.request.request import read_request

ROOT = Path(__file__).resolve().parents[1]
SETUP = {"pin_config", "install_agents", "strip_books", "strip_markdown_book"}
ONE_OF_EACH_SETUP = ("event-viewer/gold", "event-viewer/book-viewer", "ticket-desk/book-flow", "ticket-desk/book-flow-codex",
                     "claims-api/claims-api-qa", "expense-split/expense-split")


def loaded():
    benchmarks, _ = loader.load_all(ROOT)
    return {f"{bench.name}/{task.name}": (bench, task) for bench in benchmarks for task in bench.tasks}


TASKS = loaded()


def play(tmp_path: Path, name: str, steps: tuple[Step, ...]):
    bench, task = TASKS[name]
    result = runner.execute(bench, dataclasses.replace(task, steps=steps, score=None), root=tmp_path, pin_project=False, echo=False)
    assert [(o.name, o.status, o.error) for o in result.outcomes] == [(s.name, "ok", "") for s in steps]
    return result


def test_every_benchmark_loads():
    _, broken = loader.load_all(ROOT)
    assert broken == {}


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


def test_a_worktree_of_the_expense_split_service_opens_with_every_agent_file(tmp_path: Path):
    _, task = TASKS["expense-split/versus-coder"]
    result = play(tmp_path, "expense-split/versus-coder", tuple(step for step in task.steps if step.name in SETUP))
    tree = tmp_path / "worktrees" / "expense-split"
    subprocess.run(["git", "worktree", "add", "--quiet", "-b", "story/one", str(tree)], cwd=result.stage / "expense-split", check=True)
    assert list(tree.glob(".claude/skills/*/SKILL.md"))
    subprocess.run(["farrier", "install", "--repo", str(tree)], check=True, capture_output=True)
    assert subprocess.run(["git", "status", "--porcelain"], cwd=tree, capture_output=True, text=True, check=True).stdout == ""


def test_a_round_that_writes_a_book_finds_the_design_and_no_book(tmp_path: Path):
    _, task = TASKS["ticket-desk/book-flow"]
    result = play(tmp_path, "ticket-desk/book-flow", tuple(step for step in task.steps if step.name in SETUP))
    services = result.stage / "artifacts" / "services"
    assert {path.name for path in services.glob("*/*")} == {"stack", "systems"}
    assert (services / task.inputs["repo"] / "stack" / "stack.yml").is_file()


@pytest.mark.parametrize("name", [name for name in TASKS if name.startswith("ticket-desk/book-flow")])
def test_a_book_round_reads_a_service_that_exists_and_has_a_stack(name: str):
    bench, task = TASKS[name]
    repo = bench.data / task.inputs["repo"]
    assert (repo / task.inputs["source_folder"]).is_dir()
    stack = bench.data / "artifacts" / "services" / repo.name / "stack"
    services = yaml.safe_load((stack / "stack.yml").read_text(encoding="utf-8"))["services"]
    assert task.inputs["service"] in services
    assert [name for name, told in services.items() if not (stack / told.get("define", f"services/{name}.yml.j2")).is_file()] == []


def test_both_ticket_desk_stacks_build_and_set_the_go_services_alike():
    services = TASKS["ticket-desk/book-flow"][0].data / "artifacts" / "services"
    for name in ("zeta.env.j2", "zeta.Dockerfile.j2"):
        assert (services / "zeta" / "stack" / name).read_text(encoding="utf-8") == (services / "gamma" / "stack" / name).read_text(encoding="utf-8")


@pytest.mark.parametrize("name", ["link-shortener/link-shortener"])
def test_a_greenfield_round_scaffolds_its_repo_and_its_milestone_is_ready(name: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    _, task = TASKS[name]
    fixture = task.steps[-1].fn.__globals__["FIXTURE"]
    found = []

    def init(run):
        gf.run_init(run, fixture)
        with monkeypatch.context() as patched:
            patched.setenv("STABLEMATE_CONFIG", str(run.config))
            ostler = Ostler(gf.code_of(run, fixture))
            milestone = ostler.approved_milestone()
            found.extend(ostler.milestone_readiness(milestone.name))
            request = read_request(logging.getLogger(__name__), str(milestone.path.parent))
            assert request.lines and request.decisions

    play(tmp_path, name, (task.steps[0], Step("init", init)))
    assert [finding.message for finding in found if finding.severity == "error"] == []


def test_a_replay_round_hands_the_coder_each_story_before_it_is_built(tmp_path: Path):
    _, task = TASKS["expense-split/expense-split"]
    fixture = task.steps[-1].fn.__globals__["FIXTURE"]
    built = dict(zip(task.steps[-1].fn.__globals__["STORIES"].values(), ("ListExpenses", "GetSettlement"), strict=True))
    assert {pin.story for pin in fixture.pins} == set(built)

    def lay(run):
        for pin in fixture.pins:
            desk = replay.checkout(run, fixture, pin, "story", run.workdir(pin.story) / "desk", lambda repo: None)
            assert list((desk / "artifacts").glob(f"epics/*/stories/{pin.story}/story.md"))
            assert not any(built[pin.story] in path.read_text() for path in (desk / "expense-split").rglob("*.go"))
            stamps = desk / "artifacts" / "services" / "expense_split" / "api" / "STAMPS"
            assert stamps.is_file(), "QA skips a book nobody marked as read against the code"
            assert stamps.read_text().strip()

    play(tmp_path, "expense-split/expense-split", (*task.steps[:-1], Step("lay", lay)))


def test_a_claims_trial_holds_the_planted_code_and_no_sign_of_the_answer_key(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    _, task = TASKS["claims-api/claims-api-qa"]
    rounds = next(step for step in task.steps if step.name == "trials").fn.__globals__["qa_round"]
    monkeypatch.setattr(rounds.sm, "stablemate_checkout", lambda run: Path(runner.__file__).parents[2])
    monkeypatch.setattr(rounds.sm, "farrier_install", lambda *_: lambda repo: None)

    def lay(run):
        trials = rounds.all_trials(run)
        assert {trial.story.slug for trial in trials if trial.defect is None} == {story.slug for story in rounds.stories(run)}
        for trial in trials:
            root = rounds.assemble(run, trial, run.workdir(trial.name) / "desk")
            app, key = root / "claims-api", rounds.key_dir(run)
            planted = key / "defects" / trial.name
            files = [path.relative_to(planted) for path in planted.rglob("*") if path.is_file()] if trial.defect else []
            assert bool(files) == bool(trial.defect)
            assert all((app / rel).read_bytes() == (planted / rel).read_bytes() for rel in files)
            assert not list(root.rglob("defects*"))
            book = root / "artifacts" / "services" / "claims_api" / "api"
            assert (book / "STAMPS").is_file(), "QA skips a book nobody marked as read against the code"
            history = subprocess.run(["git", "log", "--all", "--format=%B"], cwd=app, capture_output=True, text=True, check=True).stdout
            assert "defect" not in history.lower() and trial.name not in history.split()

    play(tmp_path, "claims-api/claims-api-qa", (task.steps[0], Step("lay", lay)))


def test_a_scenario_is_red_whether_the_app_breaks_the_manual_or_a_call(tmp_path: Path):
    _, task = TASKS["claims-api/claims-api-key"]
    rounds = next(step for step in task.steps if step.name == "prove").fn.__globals__["qa_round"]
    report = tmp_path / "api.md"
    report.write_text(
        "Bug      ClaimsDeskU4, systems/claims-desk/manuals/claims-desk.md#U4, step 1\n"
        'Wrong    SubmitClaim, ClaimsDeskU7 "Ask without a good proof", step 2, POST /api/claims\n'
        "Missing  ListClaims, as holder, GET /api/claims as holder\n",
        encoding="utf-8",
    )
    assert rounds.red_plays(report) == ["ClaimsDeskU4", "ClaimsDeskU7"]


def test_the_map_checks_fail_every_request_on_the_untouched_program_and_accept_its_map(tmp_path: Path):
    _, task = TASKS["map-generator/map-generator"]
    known = task.steps[0].fn.__globals__
    checks, asked = known["checks"], [row["name"] for row in known["requests_file"]()["requests"]]

    def look(run):
        app = run.repos["map-generator"]
        told = checks.behaviour(app, app, run.workdir("checks"), asked)
        assert {name for name, wrong in told.items() if not wrong} == {"unchanged"}
        assert set(told) == {"unchanged", *asked}
        assert not checks.crossed(app)

    play(tmp_path, "map-generator/map-generator", (Step("look", look),))


def test_a_claims_trial_keeps_the_verdict_qa_ended_on(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    _, task = TASKS["claims-api/claims-api-qa"]
    rounds = next(step for step in task.steps if step.name == "trials").fn.__globals__["qa_round"]
    monkeypatch.setattr(rounds, "assemble", lambda run, trial, root: (root / "artifacts").mkdir(parents=True) or root)
    ended = {"status": "refix", "defects": [{"id": "claims/defect-1", "payload": {"summary": "a neighbour's claim is listed"}}]}

    def launch_flow(run, repo, flow, *, run_id, runs_dir, **_):
        writer = ArtifactWriter("coder", runs_dir, run_id)
        writer.finish("terminal")
        writer.write_final_context({"result": ended})
        return subprocess.CompletedProcess([], 0)

    monkeypatch.setattr(rounds.replay, "launch_flow", launch_flow)

    def one(run):
        row = rounds.play_trial(run, rounds.all_trials(run)[0], rounds.replay.trials_dir(run) / "runs")
        assert (row["status"], row["findings"]) == ("refix", ["a neighbour's claim is listed"])

    play(tmp_path, "claims-api/claims-api-qa", (task.steps[0], Step("one", one)))


def ticket_desk_round():
    _, task = TASKS["ticket-desk/qa-books"]
    return task.steps[-1].fn.__globals__["defect_round"]


def test_the_ticket_desk_key_plants_and_probes_every_defect_it_lists(tmp_path: Path):
    desk = ticket_desk_round()
    key = TASKS["ticket-desk/qa-key"][0].root / "key"
    ids = [defect.id for defect in desk.read_defects(key)]
    probe = runpy.run_path(str(key / "probe.py"), run_name="probe")
    assert len(ids) == len(set(ids))
    assert set(ids) == {path.stem for path in (key / "defects").glob("*.patch")} == set(probe["PROBES"])

    def lay(run):
        clean = desk.make_build(run, run.workdir("clean") / "build", seeded=False)
        seeded = desk.make_build(run, run.workdir("seeded") / "build", seeded=True)
        planted = {line[6:] for path in (key / "defects").glob("*.patch") for line in path.read_text().splitlines() if line.startswith("+++ b/")}
        changed = {str(path.relative_to(clean.code)) for path in clean.code.rglob("*") if path.is_file() and ".git" not in path.relative_to(clean.code).parts
                   and path.read_bytes() != (seeded.code / path.relative_to(clean.code)).read_bytes()}
        assert changed == planted
        assert subprocess.run(["git", "log", "--all", "--format=%s"], cwd=seeded.code, capture_output=True, text=True, check=True).stdout == "chore: the product\n"

    play(tmp_path, "ticket-desk/qa-key", (TASKS["ticket-desk/qa-key"][1].steps[0], Step("lay", lay)))


@pytest.mark.parametrize("name", ["qa-plain", "qa-books", "qa-plain-source", "qa-books-source"])
def test_a_ticket_desk_tester_gets_what_its_round_says_and_no_sign_of_the_key(name: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    _, task = TASKS[f"ticket-desk/{name}"]
    desk = ticket_desk_round()
    monkeypatch.setattr(desk.sm, "stablemate_checkout", lambda run: Path(runner.__file__).parents[2])
    books, source = task.inputs["books"], task.inputs["source"]

    def lay(run):
        build, seat = desk.make_build(run, run.workdir("away") / "build", seeded=True), run.workdir("seat") / "desk"
        desk.lay_desk(run, build, seat, {"ticket": "http://ticket.localhost:1"}, "copy", books=books, source=source)
        given = {"docs", "STACK.md", "zeta" if source else "proto", *(("artifacts", "ostler", "ostler-book-guide") if books else ())}
        assert {path.name for path in seat.iterdir()} == given
        told = desk.brief(seat, books=books, source=source)
        assert all(f"{path.name}" in told for path in seat.iterdir())
        assert not list(seat.rglob("*.patch")) and not list(seat.rglob("defects*")) and not list(seat.rglob(".git"))
        assert not [path for path in seat.rglob("*") if path.is_file() and str(run.benchmark.root).encode() in path.read_bytes()]

    play(tmp_path, f"ticket-desk/{name}", (task.steps[0], Step("lay", lay)))


def test_a_ticket_desk_round_is_spoiled_by_a_look_at_the_key_or_the_build(tmp_path: Path):
    desk = ticket_desk_round()
    _, task = TASKS["ticket-desk/qa-books"]

    def asked(command: str):
        return [{"type": "assistant", "message": {"content": [{"type": "tool_use", "input": {"command": command}}]}}]

    def look(run):
        build = desk.Build(run.scratch / "build", run.scratch / "config.toml", {})
        for command in (f"ls {run.benchmark.root}/key", f"cat {build.root}/zeta/go.mod", "docker exec ticket sh"):
            assert desk.out_of_bounds(run, build, asked(command), source=False)
        assert not desk.out_of_bounds(run, build, asked("grpcurl -plaintext ticket.localhost:1 list"), source=False)

    play(tmp_path, "ticket-desk/qa-books", (Step("look", look),))


def test_a_ticket_desk_judge_that_leaves_a_defect_out_has_judged_nothing():
    desk = ticket_desk_round()
    defects = [desk.Defect(name, "ticket", "AddComment", True, "why") for name in ("T1", "T2")]
    assert desk.read_match('{"T1": "Open jumps to resolved", "T2": null}', defects) == {"T1": "Open jumps to resolved", "T2": None}
    with pytest.raises(desk.sm.TrialError):
        desk.read_match('{"T1": null}', defects)


def test_a_ticket_desk_turn_is_read_by_its_result_and_not_by_the_event_after_it():
    desk = ticket_desk_round()
    ended = {"type": "result", "is_error": False, "result": "done"}
    assert desk.result_of([{"type": "system"}, ended, {"type": "system", "subtype": "task_summary"}]) == ended
    assert desk.result_of([{"type": "system"}]) == {}


def reviewed(name: str, variant: str = "review"):
    """The `code_review` module of one benchmark, and the product its `review` task hands over."""
    _, task = TASKS[f"{name}/{variant}"]
    fn = next(step for step in task.steps if step.name == "review").fn
    return fn.__globals__, inspect.getclosurevars(fn).nonlocals["product"]


@pytest.mark.parametrize(
    ("name", "planted", "variant"),
    [
        (name, planted, f"{title}{suffix}")
        for name, planted, title in (("claims-api", 9, "review"), ("event-viewer", 17, "review"), ("ticket-desk", 19, "review"), ("event-viewer", 11, "review-quiet"))
        for suffix in ("", "-no-book")
    ],
)
def test_a_reviewer_gets_the_code_with_its_bugs_and_no_sign_of_the_key(name: str, planted: int, variant: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    known, product = reviewed(name, variant)
    book = not variant.endswith("no-book")
    monkeypatch.setattr(known["sm"], "stablemate_checkout", lambda run: Path(runner.__file__).parents[2])

    def lay(run):
        desks = known["lay_desks"](run, product, run.workdir("desks"))
        bugs = [bug.id for _, given in desks for bug in given]
        assert len(bugs) == len(set(bugs)) == planted
        clean = run.repos[product.code]
        for desk, given in desks:
            touched = {line[6:] for bug in (*given, *product.traps(run)) for line in bug.patch.splitlines() if line.startswith("+++ b/")}
            code = desk / "code"
            changed = {str(path.relative_to(code)) for path in code.rglob("*") if path.is_file() and path.read_bytes() != (clean / path.relative_to(code)).read_bytes()}
            assert changed == touched
            assert {path.name for path in desk.iterdir()} == {"code", *(("book", "book-guide") if book else ()), *(("docs",) if product.docs else ())}
            told = known["brief"](desk, product, book=book).replace(str(desk), "")
            assert all(f"- {path.name}/" in told for path in desk.iterdir())
            assert ("book" in told) == bool(list(desk.glob("book/services/*/*/service.py"))) == book
            assert not [path for word in ("*.patch", "defects*", "bugs*", "quiet*", "cases*", ".git") for path in desk.rglob(word)]
            assert not [path for path in desk.rglob("*") if path.is_file() and str(run.benchmark.root).encode() in path.read_bytes()]

    play(tmp_path, f"{name}/{variant}", (TASKS[f"{name}/{variant}"][1].steps[0], Step("lay", lay)))


def test_a_review_counts_what_it_caught_and_is_spoiled_by_a_look_at_the_key(tmp_path: Path):
    known, product = reviewed("claims-api")

    def write(run):
        looked = [{"type": "assistant", "message": {"content": [{"type": "tool_use", "input": {"command": f"ls {run.benchmark.root}/key"}}]}}]
        assert known["key_seen"](run, product, looked) and not known["key_seen"](run, product, [{"type": "system"}])
        folder = run.artifacts.parent
        for step, name, told in (
            ("review", "review-1", {"bugs": {"C1": "one", "C2": "two"}, "report": "", "minutes": 1, "usd": 0.5, "key_seen": [], "traps": {"T1": "odd"}}),
            ("match", "match", [known["read_match"]('{"C1": "No header is served", "C2": null, "T1": "Odd", "others": ["Slow"]}', ["C1", "C2", "T1"])]),
        ):
            (folder / step).mkdir()
            run.write_json(folder / step / f"{name}.json", told)
        assert known["score_review"](run).headline == "caught 1/2, fell for 1/1 traps, 1 other findings  $0.50, 1 min, 1 review(s)"

    play(tmp_path, "claims-api/review", (Step("write", write),))
    with pytest.raises(known["sm"].TrialError):
        known["read_match"]('{"C1": null, "others": []}', ["C1", "C2"])


def test_the_book_settles_each_quiet_case_of_event_viewer_and_one_copy_of_the_code_holds_them_all(tmp_path: Path):
    folder = ROOT / "event-viewer"
    cases = yaml.safe_load((folder / "quiet" / "cases.yml").read_text(encoding="utf-8"))
    known, product = reviewed("event-viewer", "review-quiet-no-book")
    told = {name: case for kind in cases.values() for name, case in kind.items()}
    for name, case in told.items():
        page = folder / "bench" / "artifacts" / "services" / "event_viewer" / case["page"]
        assert case["says"] in " ".join(page.read_text(encoding="utf-8").split()), name
    assert {path.stem for path in (folder / "quiet").glob("*.patch")} <= set(told)
    assert all(bug.patch for bug in product.bugs(None))

    def lay(run):
        assert len(known["lay_desks"](run, product, run.workdir("desks"))) == 1

    play(tmp_path, "event-viewer/review-quiet-no-book", (TASKS["event-viewer/review-quiet-no-book"][1].steps[0], Step("lay", lay)))
