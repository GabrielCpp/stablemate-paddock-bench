---
name: bench-expense-split-go-qa
description: "Go API — local-run / smoke QA. How to boot the API locally and exercise a touched endpoint with curl, and the observable success signal. Use when QA-ing or smoke-running a Go backend story."
metadata:
  generated_by: farrier
  source: library/skills/stacks/go/go-qa/SKILL.md
  resolve: "farrier source .claude/skills/bench-expense-split-go-qa/SKILL.md"
  do_not_edit: "generated — run the `resolve` command below for this machine's editable source path, edit that, then `make agent-install` to regenerate"
---

# Go API — local-run / smoke QA

Use this to **run the backend locally and exercise the endpoint a story touched** — the proof that the
code actually boots and serves, not just that unit tests pass. The tool is **`curl`** (or any HTTP
client) against the locally-running server.

Bound every command with a wall-clock `timeout` (see [`generated infra-cli-writer instruction file when installed`](generated infra-cli-writer instruction file when installed))
so a hung boot or request fails fast instead of stalling QA.

## Bring the API up locally

Use the project's documented local-stack runbook — do **not** invent commands. Typical shape:

```bash
# Local dependencies (DB + auth/storage emulators), if the project has a devstack target.
# Generous timeout: the FIRST run pulls Docker images, which on a cold cache legitimately
# takes minutes — let the download finish rather than treating it as a failure/operator block.
# Warm runs return in seconds.
timeout 1800 make -C api dev-stack-up

# The API server (reads the local config, STAGE=local):
( cd api && STAGE=local timeout 1800 go run ./cmd/server & )

# Teardown when done:
timeout 60 make -C api dev-stack-down
```

The exact targets/flags live in the repo's `generated developer instruction file when installed` and the
`api/Makefile`; the boot command also appears in the plan's
**Local run (smoke)** section. Prefer those over the template above.

## Exercise the touched path

`curl` the endpoint(s) the story added or changed, with a real (emulator/seeded) auth token where the
route requires it. Walk the actual request the story enables, the way the client will.

```bash
# Example — adjust path/method/auth to the story:
timeout 30 curl -sS -i http://localhost:18080/<touched-endpoint>
```

## Success signal — what "it runs" means

- The server **boots with no panic** (watch the boot log).
- The touched endpoint returns a **genuine status** — its real 2xx/4xx for the input, **not**
  connection-refused (server never came up) and **not** a boot-time 500 (it crashed on first request).
- For a CLI-style/background path, the operation completes against local fixtures and produces the
  effect the story describes.

A panic, a connection-refused, or an unexpected 500 on the touched path is a **defect to FIX now** —
not something to discover in QA or hand off. If the local stack genuinely cannot be brought up here
(no Docker, an operator-only dependency), report `blocked` naming exactly what was missing — never
`done`.

## Capture proof

Save a short artifact beside the story (its `qa/` or spec dir): the server boot log line plus the
endpoint's response (status + body). Do not assert "it runs" without evidence.
