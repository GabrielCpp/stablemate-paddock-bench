---
type: fixture
slug: seeded-attachment
title: Seeded attachment
---
# Seeded attachment

Names one of the three files the seed loads, for a journey that opens it. The step only prints the
id. It changes nothing.

- args: id
- provides:
  - attachment_id — the id of the seeded file, such as `AT-1`
    - from: [name](#name)
    - read: attachment_id

## Steps

### name

- kind: run
- run: printf '{"attachment_id":"%s"}' "$id"
