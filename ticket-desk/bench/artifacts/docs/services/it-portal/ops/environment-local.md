---
type: environment
slug: environment-local
title: it-portal local
---
# it-portal local

The portal and a private compose project of the backend it calls, all on this machine, as
[the runbook](local.md) starts them. The backend publishes its ports on loopback only.

- selector: the default when no environment is named
- services:
  - it-portal: http://localhost:5374
  - identity provider: http://127.0.0.1:29000
  - gRPC services: 127.0.0.1:52051 to 127.0.0.1:52059
- backing:
  - file store: http://localhost:24566, the backend's AWS emulator
- local-only: true
