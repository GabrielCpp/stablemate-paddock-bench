---
type: fixture
slug: signed-in-customer
title: Signed-in customer
---
# Signed-in customer

- provides:
  - stamp — a number unique to this scenario, for titles and replies the walk types
    - from: [stamp](#stamp)
    - read: stamp
- lifetime: scenario
- launch-screen: [Home](../gui/screens/home.md)

The fixture clears the app, then signs the device in as the seeded customer Dana Customer
(`dana@example.com`) through the app's own [Sign in](../gui/screens/sign-in.md) screen and the
issuer's account chooser. The Maestro flow it runs is
[sign-in-dana.yaml](../ops/sign-in-dana.yaml). It waits for the Home greeting, so a sign-in that
does not land on Home fails the fixture before any claim runs.

Dana holds the `customer` role. The seed gives Dana three devices (ThinkBook 14 `LT-1002`,
Pixel 9 `PH-3001`, Office suite seat `LC-5001`) and four open tickets, among them "Webcam is
blurry". The fixture creates nothing on the backend. A walk that files a ticket or a reply
types the `stamp` into it, so each lap's record is told apart from every earlier one.

## Steps

### clear-app

- kind: run
- run: adb -s emulator-5580 shell pm clear com.example.kappa

### sign-in

- kind: run
- run: maestro --device emulator-5580 test docs/services/kappa/ops/sign-in-dana.yaml >&2

### stamp

- kind: run
- run: printf '{"stamp":"%s"}' "$(date +%s%N | cut -c9-15)"
