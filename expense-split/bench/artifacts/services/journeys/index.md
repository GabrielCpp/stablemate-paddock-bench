# User journeys

A **user journey** is the ordered path a real user takes through the UI to reach a feature — by
navigating (tapping / clicking) from a known entry point, **never** by jumping straight to a deep
link, URL, route, or screen id. QA follows the documented journey to reach the screen under test the
way a user actually does, and records the journey it used so the next run inherits it.

Why this exists: jumping straight to a deep link skips the very navigation a story has to make work,
and a hand-typed link can land in a state no real user reaches (e.g. a deep link 500s while the same
screen *reached through the picker* is fine). The only navigation that proves the journey is the journey.

## Journeys are per platform

A project may ship a **web UI, a mobile app, or both**, and the same feature is reached differently on
each (a browser nav bar vs. a mobile tab bar; Playwright vs. Maestro). So journeys are organized by
platform:

```
docs/features/journeys/
  web/      <flow>.md     # driven with the web QA tool (e.g. Playwright)
  mobile/   <flow>.md     # driven with the mobile QA tool (e.g. Maestro)
  …                       # add a folder per platform the project ships (desktop, cli, …)
```

A single-platform project may keep the files flat under `journeys/` and name the platform in each file.
Two platforms that genuinely share the identical flow can use one file that lists both platforms.

## One journey file = one flow

Keep it **tool-agnostic** — describe what the user *does*, not selectors or URLs:

```markdown
---
platform: web          # web | mobile | desktop | cli  (or "web, mobile" if identical)
entry: sign-in page    # where the journey starts
---

# Create a project and open it

1. Sign in.
2. Open the **Projects** selector in the top nav / tab bar.
3. Tap/click **+ Add** → fill the form → **Save**.
4. You land on the new project; reopen it later from the same selector.

> Reach every later screen by continuing from here — never deep-link a URL / route / screen id.
```

## Rules QA follows

- **Drive the UI from the entry point**; never deep-link past it. The sole exception is a story whose
  explicit, written subject *is* direct-URL / deep-link entry — then that IS the test; say so.
- **An error on any step** (error page / overlay / 500 / crash / blank feature) is a QA **fail** —
  report the failing step; never navigate somewhere that works and screenshot *that* as a pass.
- **Missing or stale journey?** Write or fix it here as part of the QA pass, then proceed. The proof
  screenshot must be of the target feature **reached through the journey**.

## Executable backing (regression suite)

Each journey should also have a **committed regression test** that walks the same path against the
**real stack** and **fails on any server error (5xx) / crash / error page** — so a journey that breaks
outside any single story's scope (the classic "a widget renders on top of a 500 page" miss) is caught
automatically. The test driver is per platform:

- **web** → a Playwright spec `web/e2e/journeys/<flow>.journey.spec.ts`, run with `make e2e-journeys`
  (drives the live API + auth emulator, **no** `/api` mocking). See `web/e2e/journeys/README.md`.
- **mobile** → a Maestro flow (e.g. `app/maestro_flows/<flow>.yaml`), run on the emulator.

The coder workflow's **regression** step runs the suite for the touched platform on any UI change and
routes a failure into the QA-fix loop. When you add or change a journey markdown here, add or update its
backing spec too.
