---
type: fixture
slug: signed-in-dana
title: Signed-in Dana
---
# Signed-in Dana

The browser holds a session for the seeded customer Dana Customer, `dana@example.com`. The
identity provider serves a fixed list of seeded accounts, so no scenario can sign a new account
in. The scenarios that change data sign in as Dana and change only records they create
themselves, such as a ticket with a fresh title. The settings scenarios are the one exception:
they switch Dana's time zone between `Europe/Lisbon` and `Europe/Berlin`, a value no other
scenario reads.

- lifetime: scenario

## Steps

### sign-in

- kind: seed
- open: [Home](../gui/screens/home.md)
- arrange: click("text=dana@example.com")
