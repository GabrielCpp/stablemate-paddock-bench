---
type: concept
slug: caller-roles
title: Caller roles
---
# Caller roles

Every rpc of the [SLA service](../grpc/sla-service.md) reads the caller from the
`authorization: Bearer <token>` metadata. The token is either an OIDC token the identity
provider signed or the shared service token other services carry. A call with no token, or a
token whose scheme is not `Bearer`, ends with `UNAUTHENTICATED` and the message
`missing credentials`. A token the identity provider did not sign, or one that expired, ends with
`UNAUTHENTICATED` and the message `invalid token`.

The service then asks the user service who the caller is and keeps the answer for 30 seconds per
account. The role the user service holds decides what the caller may do:

| role | reads policies, at-risk and attainment | edits policies | reads a ticket's timers |
| --- | --- | --- | --- |
| customer | no, `PERMISSION_DENIED` | no, `PERMISSION_DENIED` | only a ticket the ticket service lets them read |
| agent | yes | no, `PERMISSION_DENIED` | any ticket |
| admin | yes | yes | any ticket |
| service token | yes | yes | any ticket |

The seeded accounts are `casey` and `dana` (customers), `alex`, `blair` and `morgan` (agents)
and `admin`. In the local stack the OIDC mock signs a token for an account at
`GET /tokens/<account>` on port 9000.

- code: `repo://zeta/sla/service/service.go::staff` @650d6c0ab401
- code: `repo://zeta/sla/app/container.go::NewContainer` @e54dc298d68d
