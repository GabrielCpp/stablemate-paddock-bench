# event-viewer

## Goal

event-viewer asks whether a service book proves the outside services an app depends on, through local stand-ins. The committed books are the answer key.

## Stack

- `viewer`, one Go program: its API lists the newest events, and its queue handler stores what EventBridge sends.
- `web`, a SvelteKit server and the page it serves.
- `evctl`, the command-line tool that lists and sends events, and changes the key that signs readers in.
- `infra`, the terraform that deploys the server, the handler and the page as separate containers. DynamoDB, SQS and EventBridge run on floci.
- Sign-in through zeroauthy, and the LaunchDarkly flag `show-event-detail`.
- One book per service in `bench/artifacts/services/event_viewer`, as `agents.yml` lists them, plus the stack and what the books share. The books of Auth0 and LaunchDarkly are in `bench/artifacts/services/third_party`. `bench/artifacts` is the artifacts folder and `bench/event-viewer` holds the code alone.

## Tasks

- `gold` checks the four committed books against the code, plays them on a stack of their own and scores the findings. It then plays the viewer's book with three patches of `bugs/`: one serves a refused reader, one ignores the flag and one swaps an event's type and source. The headline counts those that turned the book red. It is the baseline, and the check that the stack still comes up. Like `catch-up`, its last step keeps the round in `out/running/` until the round is accepted.
- `bugs` plays the three books on the sound app, then the scenarios on the app with one patch of `bugs/` at a time. Each patch breaks a promise of a manual the way a developer would by accident. Its headline gives the planted bugs caught at the manual's own use case, and the false alarms on the sound app.
- `review` sends an agent to find the 17 patches of `bugs/` by reading alone. It gets the code with the bugs in it, the books and the guide to their format, and nothing runs. Patches that change the same lines go to separate reviews. `bugs/bugs.yml` says what each patch breaks. A model then decides which planted bugs its report describes. The score says how many were caught and lists every other finding, which may be a false alarm or a real bug nobody planted.
- `review-no-book` is the same review without the books and their guide, to show what the books add.
- `review-quiet` is a review with the harder cases of `quiet/`. It plants eleven bugs in tidy code whose own tests pass, and only a line of the books says each one is wrong. It also has three traps, places that look wrong and are right, and the books say why. The headline counts the bugs caught and the traps the reviewer reported as bugs. `quiet/cases.yml` lists each case with the line of the book that settles it.
- `review-quiet-no-book` is the same without the books.
- `book-viewer` deletes the books, has the okf-book workflow write the viewer's book from the code, then plays it. Its headline gives the findings left in the written book and how many of the same three patches it turned red on. A run whose log names the committed books or the patches is reported as a caveat.
- `catch-up` stamps the committed books, then commits the three code changes of `changes/` one at a time and runs the okf-book catch-up after each. A shorter list must reach the viewer's book and evctl's, a refactor must rewrite no book, and a new flag must reach evctl's book alone. Its headline says whether each run did that, and what it cost. Its last step keeps the round in `out/running/` with the headline in `verdict.json`. Put an empty file named `ACCEPTED` in the round's folder and run `paddock resume event-viewer catch-up` to finish it.

## Skills

The app's `agents.yml` selects the skills of its stack, Go and DynamoDB. A step has farrier install them into the staged app. The workflows' own skills, such as the book's format, are read from the home folder. `farrier install --user` puts them there.
