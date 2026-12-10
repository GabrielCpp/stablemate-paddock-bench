# stablemate-paddock-bench

This repo holds the benchmarks paddock runs against stablemate's workflows. Each fixture is plain files, with no git history inside.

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

Files beside `tasks.py`, such as rubrics, milestones and books, are inputs the tasks read.

## Benchmarks

| Benchmark | Question |
|---|---|
| claims-api | Does QA catch seeded defects in an API with no screen? |
| event-viewer | Does a book prove the outside services an app depends on? |
| expense-split | Does a review loop converge on a fixture with no answer key? |
| link-shortener | Can genesis, author and coder build a small Go service from a milestone? |
| ticket-desk | Do the book and coder flows hold up on a multi-repo, multi-stack product? |

## State

paddock still reads `gold/<benchmark>/data/` as git repos under `paddock_dir`. It does not read this layout yet. Until it does, these files are the reference copy of each fixture.
