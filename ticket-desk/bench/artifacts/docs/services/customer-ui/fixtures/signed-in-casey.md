---
type: fixture
slug: signed-in-casey
title: Signed-in Casey
---
# Signed-in Casey

The browser holds a session for the seeded customer Casey Customer, `casey@example.com`. The
local identity provider lists the seeded accounts as one button each, labelled with the name,
the email and the role, and signs in whoever is picked. The scenarios that sign in as Casey
only read: Casey's six open tickets, four devices and empty inbox stay as the seed left them.

- lifetime: scenario

## Steps

### sign-in

- kind: seed
- open: [Home](../gui/screens/home.md)
- arrange: click("text=casey@example.com")
