---
type: fixture
slug: signed-in
title: Signed in
---
# Signed in

A phone signed in as one of the [seeded accounts](../concepts/caller.md#the-seeded-accounts). The
step asks the local identity provider for a token for the account `login` names. A token lives 15
minutes, so each scenario signs in again.

- args: login
- lifetime: scenario
- provides:
  - token — a bearer token the identity provider signed for that account
    - from: [sign-in](#sign-in)
    - read: token

## Steps

### sign-in

- kind: seed
- run: t=$(curl -fsS "http://127.0.0.1:47900/tokens/$login") && printf '{"token":"%s"}' "$t"
