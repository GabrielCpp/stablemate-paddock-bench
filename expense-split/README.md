# expense-split

## Goal

expense-split asks whether the coder's QA and docs flows converge when replayed cold on stories that already ran once. It has no answer key. The score reads what each replay did and what it cost.

## Stack

- A Go API in `bench/expense-split/api`, on Firestore through the emulator (`firebase.json`, `firestore.rules`).
- The QA stack in `qa-stack.yml` and `qa/`, driven by the `Makefile`.
- The epics, stories, specs and service books in `bench/expense-split/docs`.

## Tasks

- `expense-split` replays the QA and docs flows of five stories: create-group, group-membership, expense-record, expense-list and balance-settlement.

## State

The task does not run on these files. Each story's replay enters at a commit of the old fixture's history, such as `b3b0e0c`, and plain files carry no history. The files here are the old `bench-baseline` branch. The commit `c0478a9` sat on a side branch and is not in them.
