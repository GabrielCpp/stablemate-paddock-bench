# claims-api

## Goal

claims-api asks whether QA catches a behaviour that breaks its story, on a service with no screen. A trial hands QA one story whose code holds one planted defect. The score says how many defects QA caught, and how often it sent back a story with nothing wrong.

## Stack

- One Go HTTP service in `bench/claims-api/app`, built by the `Dockerfile` and run by `compose.yml`.
- Sign-in in `bench/claims-api/auth`.
- Three stories in `bench/artifacts/epics`: `claims-crud`, `claims-tenancy` and `claims-adjudication`.

## The answer key

`key/` holds what QA must not see, so it stays outside `bench/`.

- `defects.yml` lists nine defects, C1 to C9. Each names the story it breaks, why it is wrong, and the journey of the book that shows it.
- `defects/<id>/` holds the files a trial copies over the app to plant that defect. Every defect builds, serves and answers, so only a check of the behaviour can catch it.
- `stories.yml` says which parts of the app and of the book each story adds. `before/<story>/` holds the parts that read otherwise before that story. A cut goes back one story at a time.

The service's whole book is in `bench/artifacts/services`, with the manual it plays. A trial starts from the book as it stood before its story, and gets neither the manual nor its scenarios.

A trial runs in a folder outside this repository. A trial whose agent still read `key/` or the whole book counts as spoiled, not as caught.

## Tasks

- `claims-api-key` spends no model money. It plays the book on the clean service and on each defect, and takes about twenty minutes. Run it after any change to the app, the book or a defect.
- `claims-api-qa` runs QA on the three clean stories and on the nine defects, on opencode. A model then decides whether what QA reported is the planted defect.
- `claims-api-qa-claude` and `claims-api-qa-codex` run the same trials on Claude and on Codex.
- `review` sends an agent to find the nine defects by reading alone. It gets the code with the bugs in it, the books and the guide to their format, and nothing runs. Defects that change the same lines go to separate reviews. A model then decides which planted bugs its report describes. The score says how many were caught and lists every other finding, which may be a false alarm or a real bug nobody planted.
- `review-no-book` is the same review without the books and their guide, to show what the books add.
- `claims-api-probe-claude` runs one clean story and one defect of the same story. Run it first.
