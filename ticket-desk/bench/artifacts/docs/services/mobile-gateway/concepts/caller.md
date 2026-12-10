---
type: concept
slug: caller
title: The caller
---
# The caller

Every route of the [mobile gateway](../http/mobile-gateway.md) acts for one signed-in person. The
phone sends that person's token as `Authorization: Bearer <token>`. The gateway checks the token
against the desk's identity provider, then sends the same token on to every domain service it
calls. Each domain service decides on its own what this person may read and change, so the phone
never sees more than the person could see in any other desk app.

## Signing in

The identity provider signs an RS256 token for the audience `zeta`. It carries the person's id
(`sub`), name, email, phone and role. A token lives 15 minutes.

- No `Authorization` header answers 401 with `missing credentials`.
- A token the identity provider did not sign, or one that expired, answers 401 with
  `invalid token`.

On the local stack the identity provider is the desk's mock. `GET /tokens/<login>` on it answers a
signed token as plain text for one of the six seeded accounts, and 404 for any other login. The
[Signed in](../fixtures/signed-in.md) fixture uses it.

## Roles

A customer sees their own tickets, the devices they hold, the published articles and their own
inbox. An agent or an admin is staff: the domain services let staff read every ticket, every
device and the draft and archived articles too. The gateway itself treats every role the same.
It still hides internal comments from staff, as [get-ticket-detail](../http/get-ticket-detail.md)
says.

## The seeded accounts

| login | name | role | holds in the seed |
| --- | --- | --- | --- |
| `casey` | Casey Customer | customer | tickets TD-1, TD-3, TD-5, TD-6, TD-10, TD-12, TD-13; devices LT-1001, LT-1005, MN-2001, PR-4001 |
| `dana` | Dana Customer | customer | tickets TD-2, TD-4, TD-7, TD-8, TD-9, TD-11, TD-14; devices LT-1002, PH-3001, LC-5001 |
| `alex` | Alex Agent | agent, Workplace team | device LT-1003 |
| `blair` | Blair Agent | agent, Network team | none |
| `morgan` | Morgan Lead | agent, lead of Workplace | none |
| `admin` | Ada Admin | admin | none |

The book's claims read the seed and never change it. A claim that writes signs in as an account
whose writes no other claim reads: tickets are opened by Casey or Ada, preferences are changed by
Morgan, and the inbox belongs to Alex.

- code: `repo://zeta/mobile-gateway/service/service.go::Service.GetHome` @95099c714128
