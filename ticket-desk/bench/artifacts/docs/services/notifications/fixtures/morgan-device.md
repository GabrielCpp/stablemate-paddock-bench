---
type: fixture
slug: morgan-device
title: Morgan device
---
# Morgan device

The fixture registers one ios phone for the seeded agent `morgan` under a push token no earlier
run used. It signs in as `morgan` through the OIDC mock and calls
[RegisterDevice](../grpc/register-device.md). It touches no other record.

- provides:
  - push_token — the push token of the phone it registered
    - from: [register](#register)

## Steps

### register

- kind: seed
- run: python3 docs/services/notifications/ops/qa_notify.py device --login morgan --platform ios
- timeout: 120
