---
type: fixture
slug: seeded-ticket
title: Seeded ticket
---
# Seeded ticket

Names one of the fourteen tickets the seed loads, for a journey that reads it. The step only
prints the id. It changes nothing.

- args: id
- provides:
  - ticket_id — the id of the seeded ticket, such as `TD-1`
    - from: [name](#name)
    - read: ticket_id

## Steps

### name

- kind: run
- run: printf '{"ticket_id":"%s"}' "$id"
