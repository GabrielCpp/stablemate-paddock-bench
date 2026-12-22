# link-shortener

## Goal

link-shortener is the smoke test for the whole chain. Genesis, author and coder build a Go link shortener from the approved milestone in `product/milestones/share-short-links`, then a judge reads the code and scores its three journeys. One full round, three stories long, took about three hours and cost about $50.

## Stack

- `bench/link-shortener` starts empty. The round scaffolds one Go service, `api`, into it.
- The checks are `go build ./...` and `go test ./...` in `api`.
- The judge scores the journeys against `rubric.md`. `product/` is laid out like the product's folder in the artifacts: seven settled product pages at its top, and the milestone that links to them under `milestones/`.

## Tasks

- `link-shortener` runs the round on opencode.
- `link-shortener-claude` and `link-shortener-codex` run the same round on Claude and on Codex, under the same Claude judge.
