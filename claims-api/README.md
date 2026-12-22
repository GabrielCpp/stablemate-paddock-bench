# claims-api

## Goal

claims-api asks what the QA lane can still check when an app has no screen. Its Python book is in `bench/artifacts/services/claims_api`. It plays the eight use cases of the manual in `bench/artifacts/systems/claims-desk`. A trial plants one seeded defect in the app, and the score says whether QA caught it.

## Stack

- One Go HTTP service in `bench/claims-api/app`, built by the `Dockerfile` and run by `compose.yml`.
- Sign-in in `bench/claims-api/auth`.
- Stories in `bench/claims-api/stories`, and docs in `bench/claims-api/docs`.

## The answer key

`bench/claims-api/defects.yml` lists nine defects, C1 to C9. Each names the book obligation it breaks and the route QA should catch it by. `bench/claims-api/defects/<id>/` holds the files a trial copies over the app to plant that defect. Every defect builds, serves and answers, so only a check of the behaviour can catch it.

## Tasks

- `claims-api-qa` runs QA once per seeded defect and scores each as caught or missed.

## State

`tasks.py` does not load. It imports `paddock.tasks.frozenapp`, which stablemate removed on 2026-11-13 with the markdown book format. The fixture and its answer key are intact. The task needs a new round written against Python books.

The Python book catches all nine defects when it is played by hand. Copy the files of one defect over the app, then run `ostler book run services.claims_api.api`. Each defect turns a use case red, and the untouched app plays with no finding.
