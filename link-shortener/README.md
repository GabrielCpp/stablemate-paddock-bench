# link-shortener

## Goal

link-shortener is the smoke test for the whole chain. Genesis, author and coder build a Go link shortener from the approved milestone in `milestones/share-short-links`, then a judge plays its three journeys. A round takes about half an hour.

## Stack

- `bench/link-shortener` starts empty. The round scaffolds one Go service, `api`, into it.
- The checks are `go build ./...` and `go test ./...` in `api`.
- The judge scores the journeys against `rubric.md`. `decisions/` holds the decision records the author reads.

## Tasks

The round does not start on these files yet. `farrier init` refuses to scaffold a repo that belongs to a workspace, and paddock stages every benchmark as a workspace.

- `link-shortener` runs the round on opencode.
- `link-shortener-claude` and `link-shortener-codex` run the same round on Claude and on Codex, under the same Claude judge.
