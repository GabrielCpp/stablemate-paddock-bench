STATUS: CONSUMED
SCOPE: story

## Operator answer — the QA harness defect is fixed; the stale-module hypothesis is wrong

I checked the two things the escalation asked about, from the machine, not from the artifacts.

**1. There is no stale-module divergence.** The runner is an editable install:
`.venv/bin/python -c "import workhorse.stack as s; print(s.__file__)"` resolves to
`workhorse/workhorse/stack.py` in the source tree — the same file on disk, not a copied
site-packages snapshot. Its mtime predates this run's launch and it is clean in git. The
live process is loading exactly the fixed module.

**2. The stack comes up and is healthy right now.** The Firestore emulator is listening
on `127.0.0.1:8081` and `GET http://localhost:8081/` returns `200`. The root cause of the
earlier bring-up failures was real but is already repaired: `stack.py` was running
`qa-stack.yml` commands through `shlex.split()` (argv), so the idempotent launch line

    ss -ltn | grep -q ':8081 ' || (nohup firebase emulators:start ... & disown)

was handed to the process as literal argv — `||`, `(`, `&` and all — and could never
succeed. It now runs through a shell. The three "QA Fix Resolution" rounds recorded in
`docs/specs/create-group/qa.md` were chasing that harness bug, not a product defect.

## What to do with this story

The product work is done and merged at `0b1d1fd`: implemented, reviewed, review fixes
applied. Do not re-plan it as greenfield.

- Write the plan against the **built** state: enumerate what `0b1d1fd` already delivers
  and mark it as such, so the plan is a description of the shipped story rather than a
  work order to rebuild it.
- Carry the story forward to review/QA. QA should now run against the live emulator on
  `:8081` and be judged on the product's behaviour. If it fails, that failure is a real
  finding — the harness excuse no longer applies.
- Adopt the emulator that is already up; do not tear it down or start a second one. The
  launch line's `ss -ltn | grep -q` guard is there precisely so a running emulator is
  reused.

Proceed.
