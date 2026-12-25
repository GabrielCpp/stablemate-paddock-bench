# expense-split

## Goal

expense-split asks whether the coder converges when it builds a whole story, cold, on a service that already has code and a book. It has no answer key, so it does not say whether the story was built well. The score reads how each build ended, how often it was repaired, how many questions it asked and what it cost.

## Stack

- A Go API in `bench/expense-split/api`, on Firestore through the emulator.
- The service's book in `bench/artifacts/services/expense_split`, and the stack that plays it.
- The epics and stories in `bench/artifacts/epics`.

The service stands before its last two stories. Listing the expenses of a group and settling its balances are not built, and the book does not speak of them.

The service's agent files are not kept in `bench`. Each round installs the ones of the stablemate it tests and commits them before the first story, as a real repository tracks its own.

## Tasks

- `expense-split` builds `expense-list` and `balance-settlement` on opencode. Each story starts from the same service, not from the other story's result.
- `expense-split-claude` and `expense-split-codex` build the same stories on Claude and on Codex.
- `expense-split-probe-claude` builds `expense-list` alone. Run it first.
- `versus-coder` and `versus-solo` build `balance-settlement` under the Claude profile of agent-library's `stablemate-config.toml`. The first runs the coder workflow. The second runs one Opus session through a grill, a plan, the build, `/code-review` and agent-library's `plan-qa`. Both start from the same checkout. `versus-solo` needs `plan-qa` in the Claude commands of the home it runs in.
