# stablemate-paddock-bench

This repo holds the benchmarks that measure [stablemate](https://github.com/GabrielCpp/stablemate)'s agent workflows. paddock, stablemate's benchmark harness, runs them.

## What it is for

A change to a workflow, a prompt or a model can make agent runs better or worse, and one run on a live project cannot tell which. Each benchmark here fixes the input: a small product with its code, its docs and its planned work. paddock runs one stablemate commit against that input and scores the result. Run two commits on the same benchmark task, and the difference in score comes from the code.

The benchmarks cover what stablemate's workflows do on a real project:

- QA that catches seeded defects,
- code reviews that find seeded bugs by reading the code against its book,
- books that describe an app and prove it,
- review loops that converge,
- genesis, author and coder building a service from a milestone.

Each fixture is plain files with no git history inside, so you can read what is under test in any file browser. paddock builds the git repos from the files when a round starts.

## Layout

```
<benchmark>/
  README.md          what the benchmark measures, its stack and its tasks
  home-config.toml   the base stablemate config for every task
  tasks.py           the tasks, their steps and their scores
  bench/             the fixture, one folder per repo of the workspace
    artifacts/       the workspace's artifacts repo, always present
    <repo>/          a code repo, named after the benchmark when there is only one
```

Each benchmark states its models once, as one profile per CLI in `home-config.toml`. A task picks a profile and holds no model table. Benchmarks do not share a table, because the models are part of what a benchmark measures.

Files beside `tasks.py`, such as rubrics, milestones and books, are inputs the tasks read.

## Benchmarks

| Benchmark | Question |
|---|---|
| claims-api | Does QA catch seeded defects in an API with no screen? |
| event-viewer | Does a book prove the outside services an app depends on? |
| expense-split | Does the coder converge when it builds a story on a service that already has a book? |
| link-shortener | Can genesis, author and coder build a small Go service from a milestone? |
| map-generator | What is left of a design after several small changes, each made alone? |
| ticket-desk | Does the book flow hold up on a multi-repo, multi-stack product, and do its books help an agent asked to QA it? |

claims-api, event-viewer and ticket-desk each have a task named `review`. It hands an agent the code with planted bugs and the book, and scores the bugs the agent finds. `review-no-book` is the same without the book. event-viewer adds `review-quiet`, with bugs that only the book gives away. `code_review.py` at the root of this repo holds what the three share.

## Running

Run paddock from anywhere in this repo. paddock builds each folder of `bench/` into a git repo of one commit, so the same files always give the same commit.

```bash
paddock list
paddock run ticket-desk canary
```

A round runs in `out/running/` and moves to `out/done/` when it finishes. An interrupted round stays in `out/running/` until `paddock resume` finishes it. `out/` is not tracked.

## Checking

Run the check after any change to a task or a fixture, and after a change to paddock or farrier. It spends no agent turn and starts no stack. From a stablemate checkout:

```bash
uv run --package paddock python -m pytest -q <this repo>/tests
```

It loads every benchmark, runs the setup steps, and checks that a book removed for a round cannot be read back from git history.

## License

MIT. See [LICENSE](LICENSE).
