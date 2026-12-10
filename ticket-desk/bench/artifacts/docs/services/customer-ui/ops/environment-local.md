---
type: environment
slug: environment-local
title: Local
---
# Local

The copy [customer-ui-local](customer-ui-local.md) brings up on this machine: the app, and a
private compose project of the backend that publishes its ports on loopback only.

- selector: the default when no environment is named
- services:
  - customer-ui: http://127.0.0.1:15173
  - identity provider: http://127.0.0.1:19000
  - gRPC services: 127.0.0.1:51051 to 127.0.0.1:51059
- backing:
  - file store: http://localhost:14566, the backend's AWS emulator
- local-only: true
