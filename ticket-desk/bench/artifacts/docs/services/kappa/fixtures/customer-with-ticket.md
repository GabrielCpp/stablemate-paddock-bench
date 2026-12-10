---
type: fixture
slug: customer-with-ticket
title: Customer with a fresh ticket
---
# Customer with a fresh ticket

- provides:
  - stamp — the number in the fresh ticket's title, "Printer jams <stamp>"
    - from: [stamp](#stamp)
    - read: stamp
- lifetime: scenario
- launch-screen: [Home](../gui/screens/home.md)

The fixture signs the device in as Dana Customer, the way
[Signed-in customer](signed-in-customer.md) does, then files one ticket through the app's own
[New ticket](../gui/screens/new-ticket.md) form with the Maestro flow
[file-ticket.yaml](../ops/file-ticket.yaml). The ticket is titled "Printer jams <stamp>", has
the description "Paper jams on every second page." and the default category Software. It is
the newest ticket Dana has, so it sits on top of [My tickets](../gui/screens/ticket-list.md),
and it is open, unassigned and without comments. A walk that replies to it changes only that
ticket.

## Steps

### clear-app

- kind: run
- run: adb -s emulator-5580 shell pm clear com.example.kappa

### stamp

- kind: run
- run: printf '{"stamp":"%s"}' "$(date +%s%N | cut -c9-15)"

### sign-in

- kind: run
- run: maestro --device emulator-5580 test docs/services/kappa/ops/sign-in-dana.yaml >&2

### file-ticket

- kind: seed
- run: maestro --device emulator-5580 test -e TITLE="Printer jams $stamp" docs/services/kappa/ops/file-ticket.yaml >&2
