# ticket-desk

## Goal

ticket-desk is the fixture shaped like real work: an IT ticketing product spread over three code repos and an artifacts repo. Its tasks measure whether the book flow holds up at that size, one service at a time. No task runs the coder flow here. `brief.md` describes the product, `shape.md` its architecture and `ecosystem.md` its outside services.

## Stack

- `bench/gamma`: a Svelte web monorepo holding the customer UI and the IT portal.
- `bench/kappa`: a Flutter app for Android and iOS.
- `bench/zeta`: Go gRPC services on DynamoDB (ticket, user, notifications, asset, sla, knowledge, attachment, audit, reporting) and a REST mobile gateway.
- `bench/artifacts`: the docs home of the workspace. `services/zeta/stack` and `services/gamma/stack` hold the stack each repository's books are played on. The committed books of the gateway, the ticket service and the phone app are beside them. A round that writes a book takes them out first and keeps the stacks. The gateway and ticket books cover the calls the phone app makes. Played alone they are green. The phone book plays the ten use cases of the phone app's manual. It stays red where the app breaks a step of the manual, because the fixture keeps its defects.
- `books/services`: reference books of the Go services, in an older book format. ostler no longer plays them, so no task starts from them or scores against them.

## Tasks

- `canary` stages the fixture and pins the config. It spends no agent turn.
- `book` also installs the agents' skills. It spends no agent turn and has no score.
- `book-flow-<service>` writes one service's book with the okf-book workflow, then plays it three times, each on a stack of its own that starts from the seeded desk, and scores it. A run whose log names the reference books is reported as a caveat, because it copied its answer. Claude writes the book. `book-flow-codex` and `book-flow-ticket-codex` run the same round on Codex.

A round starts its own stack, so nothing has to run beforehand. It first brings the stack up once and takes it down, and stops there if a service does not answer. Rounds of this benchmark wait for one another, because each stack holds about 25 containers. Docker and `grpcurl` must be on the machine.
