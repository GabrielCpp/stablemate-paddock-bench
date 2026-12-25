# ticket-desk

## Goal

ticket-desk is the fixture shaped like real work: an IT ticketing product spread over three code repos and an artifacts repo. Its tasks measure two things: whether the book flow holds up at that size, one service at a time, and whether a service book helps an agent that is asked to QA the product. No task runs the coder flow here. `brief.md` describes the product, `shape.md` its architecture and `ecosystem.md` its outside services.

## Stack

- `bench/gamma`: a Svelte web monorepo holding the customer UI and the IT portal.
- `bench/kappa`: a Flutter app for Android and iOS.
- `bench/zeta`: Go gRPC services on DynamoDB (ticket, user, notifications, asset, sla, knowledge, attachment, audit, reporting) and a REST mobile gateway.
- `bench/artifacts`: the docs home of the workspace. `services/zeta/stack` and `services/gamma/stack` hold the stack each repository's books are played on. The committed books of the gateway, the ticket service and the phone app are beside them. A round that writes a book takes them out first and keeps the stacks. The gateway and ticket books cover the calls the phone app makes. Played alone they are green. The phone book plays the ten use cases of the phone app's manual. It stays red where the app breaks a step of the manual, because the fixture keeps its defects.
- `books/services`: reference books of the Go services, in an older book format. ostler no longer plays them, so no task starts from them or scores against them.

## The answer key

`key/` holds what a tester must not see, so it stays outside `bench/`.

- `defects.yml` lists 19 defects in the Go services, planted all at once. Each says which call it breaks, why that is wrong, and whether the ticket or the gateway book describes the call. Eleven are behind a call with a book, eight are not.
- `defects/<id>.patch` plants one defect. Every defect builds, serves and passes the unit tests.
- `probe.py` asks a running stack about each defect.

A tester works in a folder outside this repository. A round whose tester still named `key/`, `bench/` or the stage counts as spoiled. So does a round without the source whose tester opened the build or looked inside a container.

## Tasks

- `canary` stages the fixture and pins the config. It spends no agent turn.
- `book` also installs the agents' skills. It spends no agent turn and has no score.
- `book-flow-<service>` writes one service's book with the okf-book workflow, then plays it three times, each on a stack of its own that starts from the seeded desk, and scores it. A run whose log names the reference books is reported as a caveat, because it copied its answer. Claude writes the book. `book-flow-codex` and `book-flow-ticket-codex` run the same round on Codex.
- `qa-key` spends no model money and takes about ten minutes. It probes the clean and the seeded build for each defect: none may show on the clean one and all must show on the seeded one. It then plays the two books on both builds, which says what the books catch with no agent. Played on the seeded build, the two books show all eleven defects behind their calls. Their journeys were written with those defects known, so that number says the books keep them out, not that a book finds an unknown defect. Run it after any change to the Go services, the two books or a defect.
- `qa-plain` and `qa-books` each send one Claude agent to QA the seeded build through its running APIs, with the contract and no source. `qa-books` also gives it the books and an `ostler` that plays them. A model then decides which planted defects its report describes. The score says how many were caught, and splits them by whether the call has a book.
- `qa-plain-source` and `qa-books-source` do the same with the source of the build. The first two rounds of each found all 19, so these tasks can show a loss but no gain.
- `review` sends an agent to find the 19 defects by reading alone. It gets the code with the bugs in it, the books and the guide to their format, and nothing runs. The contract comes too, because eight defects are behind calls with no book. A model then decides which planted bugs its report describes. The score says how many were caught and lists every other finding, which may be a false alarm or a real bug nobody planted.
- `review-no-book` is the same review without the books and their guide, to show what the books add. It keeps the contract.

One QA round is one agent, and two rounds of the same task differ. Compare several rounds of each before you read a gain into a few defects.

A round starts its own stack, so nothing has to run beforehand. A `book-flow` round first brings the stack up once and takes it down, and stops there if a service does not answer. Rounds of this benchmark wait for one another, because each stack holds about 25 containers. Docker and `grpcurl` must be on the machine.
