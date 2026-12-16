# event-viewer

## Goal

event-viewer asks whether a service book proves the outside services an app depends on, through local stand-ins. The committed books are the answer key.

## Stack

- `viewer`, one Go program: its API lists the newest events, and its queue handler stores what EventBridge sends.
- `web`, a SvelteKit server and the page it serves.
- `evctl`, the command-line tool that lists and sends events.
- `infra`, the terraform that deploys the server, the handler and the page as separate containers. DynamoDB, SQS and EventBridge run on floci.
- Sign-in through zeroauthy, and the LaunchDarkly flag `show-event-detail`.
- One book per service in `bench/artifacts/services/event-viewer`, as `agents.yml` lists them, plus the stack and what the books share. `bench/artifacts` is the artifacts folder and `bench/event-viewer` holds the code alone.

## Tasks

- `gold` plays the four committed books on the local stack and scores what each dependency line proves. It is the baseline, and the check that the stack still comes up.
- `book-viewer` deletes the books, has the okf-book workflow write the viewer's book from the code, then plays it. Its headline lists each dependency the written book proves next to the gold book.
- `catch-up` stamps the committed books, then commits the three code changes of `changes/` one at a time and runs the okf-book catch-up after each. A shorter list must reach the viewer's book and evctl's, a refactor must rewrite no book, and a new flag must reach evctl's book alone. Its headline says whether each run did that, and what it cost.
