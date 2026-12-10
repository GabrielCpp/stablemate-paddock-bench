---
name: bench-expense-split-go-cli-qa
description: "Go CLI — local-run / smoke QA. How to run a touched CLI command against local fixtures/emulator and the observable success signal. Use when QA-ing or smoke-running a Go CLI story."
metadata:
  generated_by: farrier
  source: library/skills/stacks/go/go-cli-qa/SKILL.md
  resolve: "farrier source .claude/skills/bench-expense-split-go-cli-qa/SKILL.md"
  do_not_edit: "generated — run the `resolve` command below for this machine's editable source path, edit that, then `make agent-install` to regenerate"
---

# Go CLI — local-run / smoke QA

Use this to **actually run the `appctl` command a story touched**
against the local stack — proof the command builds, parses its flags, and does what the story says, not
just that unit tests pass.

Bound every command with a wall-clock `timeout` (see [`generated infra-cli-writer instruction file when installed`](generated infra-cli-writer instruction file when installed))
so a hung command fails fast.

## Bring up local dependencies

If the command talks to the DB / emulators, start the same local stack the API uses (see
[`../bench-expense-split-go-qa/SKILL.md`](../bench-expense-split-go-qa/SKILL.md) and the repo's
`generated developer instruction file when installed`):

```bash
# Generous timeout: first run pulls Docker images (cold cache takes minutes) — let it
# download rather than failing/escalating; warm runs return in seconds.
timeout 1800 make -C api dev-stack-up
# ... run the command (below) ...
timeout 60 make -C api dev-stack-down
```

## Run the touched command

Run it the way the story intends, against **local fixtures / the emulator only** — never a real/prod
backend. Use the exact invocation from the plan's **Local run (smoke)** section and
[`../bench-expense-split-go-cli-commands/SKILL.md`](../bench-expense-split-go-cli-commands/SKILL.md).

```bash
# Example — adjust to the story's command + flags:
( cd api && STAGE=local timeout 300 go run ./cmd/appctl <command> <flags> )
```

## Success signal — what "it runs" means

- The command **builds and runs** with no panic and exits 0 on the happy path (or the documented
  non-zero for an error case).
- It produces the **observable effect the story describes** — the row written/updated in the local DB,
  the file emitted, the fixture reset — verified out-of-band (e.g. query the local DB).
- Emulator-only safeguards hold: the command refuses to run against a non-local target.

A panic, a build failure, or a no-op where the story expects an effect is a **defect to FIX now**. If
the command can only run against an operator-provided environment, report `blocked` naming what was
missing — never `done`.

## Capture proof

Save the command, its output, and the verified effect (e.g. the changed DB row) beside the story.
