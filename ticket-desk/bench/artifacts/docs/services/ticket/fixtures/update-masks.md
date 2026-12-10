---
type: fixture
slug: update-masks
title: Update masks
---
# Update masks

Two `google.protobuf.FieldMask` messages an `UpdateTicket` request can carry as its `update_mask`, as the JSON objects grpcurl sends. The fixture stores nothing.

- provides:
  - title — a mask that lists the `title` path alone
    - from: [masks](#masks)
    - read: title
  - status — a mask that lists the `status` path, which no update may touch
    - from: [masks](#masks)
    - read: status
- lifetime: scenario

## Steps

### masks

- kind: seed
- run: echo '{"title":{"paths":["title"]},"status":{"paths":["status"]}}'
