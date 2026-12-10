# event-viewer

## Goal

event-viewer asks whether a service book proves the outside services an app depends on, through local stand-ins. The committed books are the answer key.

## Stack

- A Svelte page in `web` that polls a Go API in `api` for the last 50 events.
- An SQS handler in `handler`, fed by EventBridge.
- DynamoDB on floci, and terraform in `infra`.
- Sign-in through zeroauthy, and the LaunchDarkly flag `show-event-detail`.
- The `evctl` CLI in `evctl`.
- The books in `services`: the events book proves the flag, sign-in and the bus. The evctl book proves the events API and the bus.

## Tasks

- `gold` plays the committed books on the local stack and scores what each dependency line proves. It is the baseline, and the check that the stack still comes up.
- `book-events` deletes both books, has the okf-book workflow write the events book from the code, then plays it. Its headline lists each dependency the written book proves next to the gold book.
