---
type: environment
slug: environment-local
title: Local Android emulator stack
---
# Local Android emulator stack

- selector: the stack the kappa phone app is checked against
- services:
  - mobile-gateway: http://localhost:<gateway port>, a free host port per run, which the emulator reaches through its host alias
  - oidc-mock: http://localhost:<issuer port>, a free host port per run, which the emulator reaches through its host alias
- backing:
  - floci storage and queues on a free host port per run
  - the Android emulator `emulator-5580`, booted from the AVD `kappa`
- local-only: true

The [Android emulator runbook](android-emulator.md) brings this stack up.
