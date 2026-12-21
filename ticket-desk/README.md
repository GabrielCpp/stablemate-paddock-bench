# ticket-desk

## Goal

ticket-desk is the fixture shaped like real work: an IT ticketing product spread over three code repos and an artifacts repo. Its tasks measure whether the book and coder flows hold up at that size. `brief.md` describes the product, `shape.md` its architecture and `ecosystem.md` its outside services.

## Stack

- `bench/gamma`: a Svelte web monorepo holding the customer UI and the IT portal.
- `bench/kappa`: a Flutter app for Android and iOS.
- `bench/zeta`: Go gRPC services on DynamoDB (ticket, user, notifications, asset, sla, knowledge, attachment, audit, reporting) and a REST mobile gateway.
- `bench/artifacts`: the docs home of the workspace.
- `books/services`: the reference service books.

## Tasks

- `canary` stages the fixture and pins the config. It spends no agent turn.
- `book` also installs the agents' skills. It spends no agent turn and has no score.
- `book-flow-<service>` writes one service's book with the okf-book workflow, then plays it on the local stack and scores it. Claude writes the book. `book-flow-codex` and `book-flow-ticket-codex` run the same round on Codex. `book-flow-mobile-gateway-owned` starts with the books of the other services in place.

The local stack is started by hand from the fixture, on its fixed ports. The web app answers on `http://localhost:5173/`.
