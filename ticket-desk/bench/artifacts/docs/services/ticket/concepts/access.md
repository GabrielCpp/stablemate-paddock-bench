---
type: concept
slug: access
title: Who may do what
---
# Who may do what

Every call carries a bearer token as `authorization` metadata. A call without one, or with a token the OIDC issuer did not sign, ends `UNAUTHENTICATED`. The ticket service asks the user service who the caller is and keeps the answer for 30 seconds. The role comes from the token: `customer`, `agent` or `admin`. The shared service token gives the `system` role, which only services hold.

**Staff** are agents, admins and the system. A **party** of a ticket is its customer or its assignee. A **watcher** is on the ticket's watcher list.

| Who | May |
| --- | --- |
| Staff | read, list, search and summarise every ticket; edit, assign, move, cancel; link devices and articles; read history; write internal comments; add or remove any watcher |
| A party | read the ticket; comment publicly while it is not terminal |
| A watcher | read the ticket |
| The ticket's customer | everything a party may; reopen it within the window; watch or unwatch it themselves |
| Any signed-in person | open a ticket for themselves at low or normal priority; list the tickets they opened |
| The system | write SLA state with [SyncSla](../grpc/sync-sla.md) |

A refused permission ends `PERMISSION_DENIED`. Customers never see internal comments in [ListComments](../grpc/list-comments.md).
