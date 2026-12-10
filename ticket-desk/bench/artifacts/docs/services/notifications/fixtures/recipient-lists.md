---
type: fixture
slug: recipient-lists
title: Recipient lists
---
# Recipient lists

The fixture names the lists a request's repeated string fields carry. It writes nothing. Each
login names an account the stack's seed creates.

- provides:
  - alex — the list holding the seeded `alex` login alone
    - from: [lists](#lists)
    - read: alex

## Steps

### lists

- kind: run
- run: printf '{"alex": ["alex"]}'
